// Body collision and the cape cloth.
//
// BodyCapsules: the knight's collision body, measured in the Blender build off
// his real girth (body plus what it wears), as tapered capsules between bone
// heads; each end rides its own bone, so they bend with him. Anything that hangs
// on him or is held by him is pushed out of them, so it lies on him and never
// sinks into him.
//
// Cape: skinned cloth, the way game engines do character cloth (Unity's Cloth,
// PhysX/NvCloth): the cape's mesh is clustered into ~1k particles; each frame a
// particle's target is where skinning puts it, and it is free to swing from that
// target only as far as the build allows (zero along the seams it hangs from,
// most at the hem). Between, it is Verlet cloth: gravity, the wind's drag, mesh
// links that keep its size, and the body capsules it slides round instead of
// through. The mesh keeps its GPU skinning; the cloth adds a per-vertex offset
// after skinning (material.positionNode).
import * as THREE from 'three/webgpu';
import { positionLocal, attribute } from 'three/tsl';

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _d = new THREE.Vector3(), _v = new THREE.Vector3();
const _m = new THREE.Matrix4(), _p = new THREE.Vector3();

function skinnedOf( model, name ) {

	let found = null;
	model.traverse( ( o ) => {

		if ( found ) return;
		if ( o.isSkinnedMesh && ( ! name || o.name === name || o.parent?.name === name ) ) found = o;

	} );
	return found;

}

export class BodyCapsules {

	constructor( model, data ) {

		const sk = skinnedOf( model ).skeleton;
		const bone = ( name ) => {

			const i = sk.bones.findIndex( ( b ) => b.name === name );
			return { bone: sk.bones[ i ], inv: sk.boneInverses[ i ] };

		};

		this.list = ( data || [] ).map( ( c ) => {

			const A = bone( c.a ), B = bone( c.b );
			return {
				ba: A.bone, bb: B.bone, r0: c.r0, r1: c.r1, cape: !! c.cape,
				la: new THREE.Vector3( ...c.pa ).applyMatrix4( A.inv ), lb: new THREE.Vector3( ...c.pb ).applyMatrix4( B.inv ),
				wa: new THREE.Vector3(), wb: new THREE.Vector3(), name: c.a + '-' + c.b,
			};

		} );
		this.ground = - Infinity;
		this.headOn = true; // the helm capsule is the helm's: off with the helm, it shrinks to the head

	}

	update() {

		for ( const c of this.list ) {

			c.wa.copy( c.la ).applyMatrix4( c.ba.matrixWorld );
			c.wb.copy( c.lb ).applyMatrix4( c.bb.matrixWorld );

		}

	}

	/** Push the point p (of radius r) out of every capsule. Returns how far it moved. */
	collide( p, r = 0, cape = false, skip = null ) {

		let moved = 0;
		for ( const c of this.list ) {

			if ( c.cape && ! cape ) continue;
			if ( skip && skip( c ) ) continue;
			_d.subVectors( c.wb, c.wa );
			const L2 = _d.lengthSq();
			const t = L2 > 1e-9 ? Math.max( 0, Math.min( 1, _a.subVectors( p, c.wa ).dot( _d ) / L2 ) ) : 0;
			_b.copy( c.wa ).addScaledVector( _d, t );
			_a.subVectors( p, _b );
			const l = _a.length();
			let R = c.r0 + ( c.r1 - c.r0 ) * t;
			if ( c.name === 'head-head' && ! this.headOn ) R *= 0.85;
			const m = R + r;
			if ( l < m && l > 1e-7 ) {

				p.copy( _b ).addScaledVector( _a, m / l );
				moved += m - l;

			}

		}

		if ( p.y < this.ground + r ) {

			moved += this.ground + r - p.y;
			p.y = this.ground + r;

		}

		return moved;

	}

	/** How deep the point p sits inside the body (0 when clear). */
	depth( p, r = 0 ) {

		let worst = 0;
		for ( const c of this.list ) {

			if ( c.cape ) continue;
			_d.subVectors( c.wb, c.wa );
			const L2 = _d.lengthSq();
			const t = L2 > 1e-9 ? Math.max( 0, Math.min( 1, _a.subVectors( p, c.wa ).dot( _d ) / L2 ) ) : 0;
			_b.copy( c.wa ).addScaledVector( _d, t );
			let R = c.r0 + ( c.r1 - c.r0 ) * t;
			if ( c.name === 'head-head' && ! this.headOn ) R *= 0.85;
			worst = Math.max( worst, R + r - p.distanceTo( _b ) );

		}

		return worst;

	}

	/**
	 * Push a rigid object off the body: sample points (in the object's local space)
	 * are tested, and the object moves by the deepest push. Returns the push (world).
	 */
	pushRigid( obj, samples, r = 0, out = new THREE.Vector3() ) {

		out.set( 0, 0, 0 );
		obj.updateWorldMatrix( true, false );
		for ( let it = 0; it < 3; it ++ ) {

			let best = 0;
			const push = new THREE.Vector3();
			for ( const s of samples ) {

				const p = s.clone().applyMatrix4( obj.matrixWorld ).add( out );
				const q = p.clone();
				this.collide( q, r );
				const d = q.sub( p );
				if ( d.lengthSq() > best ) {

					best = d.lengthSq();
					push.copy( d );

				}

			}

			if ( best < 1e-8 ) break;
			out.add( push );

		}

		return out;

	}

}

export class Cape {

	constructor( model, caps, weather, { cell = 0.035, reach = 0.24 } = {} ) {

		const mesh = skinnedOf( model, 'cape' );
		this.ok = !! mesh;
		if ( ! mesh ) return;
		this.mesh = mesh;
		this.caps = caps;
		this.weather = weather;
		this.reach = reach;
		mesh.frustumCulled = false;
		const g = mesh.geometry;
		const P = g.attributes.position, C = g.attributes.color;
		const SI = g.attributes.skinIndex, SW = g.attributes.skinWeight;
		const n = P.count;
		this.n = n;
		// 1. particles: the mesh clustered on a grid in its bind pose
		const key = new Map();
		const cl = new Int32Array( n );
		const sum = [], cnt = [], fre = [];
		for ( let i = 0; i < n; i ++ ) {

			const k = Math.floor( P.getX( i ) / cell ) + ',' + Math.floor( P.getY( i ) / cell ) + ',' + Math.floor( P.getZ( i ) / cell );
			let c = key.get( k );
			if ( c === undefined ) {

				c = sum.length;
				key.set( k, c );
				sum.push( new THREE.Vector3() );
				cnt.push( 0 );
				fre.push( 0 );

			}

			cl[ i ] = c;
			sum[ c ].x += P.getX( i ); sum[ c ].y += P.getY( i ); sum[ c ].z += P.getZ( i );
			cnt[ c ] ++;
			fre[ c ] += C ? THREE.MathUtils.clamp( ( C.getW( i ) - 0.7 ) / 0.3, 0, 1 ) : 1;

		}

		const m = sum.length;
		this.m = m;
		this.bind = sum.map( ( s, c ) => s.multiplyScalar( 1 / cnt[ c ] ) );
		this.free = new Float32Array( m );
		for ( let c = 0; c < m; c ++ ) this.free[ c ] = fre[ c ] / cnt[ c ];
		// each particle skins with the weights of its vertex nearest its centre
		const best = new Float32Array( m ).fill( Infinity ), rep = new Int32Array( m );
		for ( let i = 0; i < n; i ++ ) {

			const c = cl[ i ];
			const d = _v.fromBufferAttribute( P, i ).distanceToSquared( this.bind[ c ] );
			if ( d < best[ c ] ) {

				best[ c ] = d;
				rep[ c ] = i;

			}

		}

		this.si = new Uint16Array( m * 4 );
		this.sw = new Float32Array( m * 4 );
		for ( let c = 0; c < m; c ++ ) for ( let k = 0; k < 4; k ++ ) {

			this.si[ c * 4 + k ] = SI.getComponent( rep[ c ], k );
			this.sw[ c * 4 + k ] = SW.getComponent( rep[ c ], k );

		}

		// bind-matrix space positions (what the bone matrices act on)
		this.bindB = this.bind.map( ( b ) => b.clone().applyMatrix4( mesh.bindMatrix ) );
		// 2. links between clusters that share a mesh edge, and second neighbours for bending
		const idx = g.index ? g.index.array : null;
		const adj = Array.from( { length: m }, () => new Set() );
		const tri = idx ? idx.length / 3 : n / 3;
		for ( let t = 0; t < tri; t ++ ) {

			const v = [ 0, 1, 2 ].map( ( k ) => cl[ idx ? idx[ t * 3 + k ] : t * 3 + k ] );
			for ( let k = 0; k < 3; k ++ ) {

				const a = v[ k ], b = v[ ( k + 1 ) % 3 ];
				if ( a !== b ) {

					adj[ a ].add( b );
					adj[ b ].add( a );

				}

			}

		}

		const links = [];
		const seen = new Set();
		const addLink = ( a, b, s ) => {

			const k = a < b ? a * m + b : b * m + a;
			if ( seen.has( k ) ) return;
			seen.add( k );
			links.push( a, b );
			this._rest.push( this.bind[ a ].distanceTo( this.bind[ b ] ) );
			this._stiff.push( s );

		};

		this._rest = [];
		this._stiff = [];
		for ( let a = 0; a < m; a ++ ) for ( const b of adj[ a ] ) addLink( a, b, 1 );
		for ( let a = 0; a < m; a ++ ) for ( const b of adj[ a ] ) for ( const c of adj[ b ] ) if ( c !== a && ! adj[ a ].has( c ) ) addLink( a, c, 0.35 );
		this.links = new Int32Array( links );
		this.rest = new Float32Array( this._rest );
		this.stiff = new Float32Array( this._stiff );
		delete this._rest;
		delete this._stiff;
		// 3. each vertex follows its own particle and its neighbours, smoothly
		this.vw = new Float32Array( n * 4 );
		this.vi = new Int32Array( n * 4 );
		const sig2 = ( cell * 0.9 ) ** 2;
		for ( let i = 0; i < n; i ++ ) {

			_v.fromBufferAttribute( P, i );
			const c = cl[ i ];
			const cand = [ c, ...adj[ c ] ].map( ( j ) => [ j, Math.exp( - _v.distanceToSquared( this.bind[ j ] ) / sig2 ) ] ).sort( ( x, y ) => y[ 1 ] - x[ 1 ] ).slice( 0, 4 );
			const s = cand.reduce( ( x, y ) => x + y[ 1 ], 0 );
			cand.forEach( ( [ j, w ], k ) => {

				this.vi[ i * 4 + k ] = j;
				this.vw[ i * 4 + k ] = w / s;

			} );

		}

		// 4. state
		this.x = new Float32Array( m * 3 );
		this.px = new Float32Array( m * 3 );
		this.tg = new Float32Array( m * 3 );
		this.dl = new Float32Array( m * 3 );
		this.disp = new THREE.BufferAttribute( new Float32Array( n * 3 ), 3 );
		this.disp.setUsage( THREE.DynamicDrawUsage );
		g.setAttribute( 'capeDisp', this.disp );
		mesh.material = mesh.material.clone();
		mesh.material.positionNode = positionLocal.add( attribute( 'capeDisp', 'vec3' ) );
		this.sk = mesh.skeleton;
		this.boneM = this.sk.bones.map( () => new THREE.Matrix4() );
		this.toWorld = new THREE.Matrix4();
		this.toLocal = new THREE.Matrix3();
		this.enabled = true;
		this.maxDepth = 0;
		this.fresh = true;
		console.log( 'cape cloth', { verts: n, particles: m, links: this.links.length / 2 } );

	}

	targets() {

		const sk = this.sk;
		for ( let k = 0; k < sk.bones.length; k ++ ) this.boneM[ k ].multiplyMatrices( sk.bones[ k ].matrixWorld, sk.boneInverses[ k ] );
		this.mesh.updateWorldMatrix( true, false );
		this.toWorld.multiplyMatrices( this.mesh.matrixWorld, this.mesh.bindMatrixInverse );
		const tg = this.tg;
		for ( let c = 0; c < this.m; c ++ ) {

			_a.set( 0, 0, 0 );
			for ( let k = 0; k < 4; k ++ ) {

				const w = this.sw[ c * 4 + k ];
				if ( w <= 0 ) continue;
				_b.copy( this.bindB[ c ] ).applyMatrix4( this.boneM[ this.si[ c * 4 + k ] ] );
				_a.addScaledVector( _b, w );

			}

			_a.applyMatrix4( this.toWorld );
			tg[ c * 3 ] = _a.x;
			tg[ c * 3 + 1 ] = _a.y;
			tg[ c * 3 + 2 ] = _a.z;

		}

	}

	reset() {

		if ( ! this.ok ) return;
		this.caps.update();
		this.targets();
		this.x.set( this.tg );
		this.px.set( this.tg );
		this.fresh = false;

	}

	update( dt ) {

		if ( ! this.ok || ! this.enabled ) return;
		if ( this.fresh ) this.reset();
		this.caps.update();
		this.targets();
		const { x, px, tg, m, free, links, rest, stiff, reach } = this;
		const sub = 2, h = Math.min( dt, 1 / 30 ) / sub;
		// the wind at the cape, as drag on heavy wool
		const wv = this.weather ? this.weather.at( _v.set( tg[ 0 ], tg[ 1 ], tg[ 2 ] ) ).clone() : new THREE.Vector3();
		const drag = 1.6;
		for ( let s = 0; s < sub; s ++ ) {

			// a substep's targets: the pinned cloth moves with the body in step
			for ( let c = 0; c < m; c ++ ) {

				const f = free[ c ], i = c * 3;
				if ( f < 0.02 ) {

					px[ i ] = x[ i ]; px[ i + 1 ] = x[ i + 1 ]; px[ i + 2 ] = x[ i + 2 ];
					x[ i ] = tg[ i ]; x[ i + 1 ] = tg[ i + 1 ]; x[ i + 2 ] = tg[ i + 2 ];
					continue;

				}

				const vx = ( x[ i ] - px[ i ] ) / h, vy = ( x[ i + 1 ] - px[ i + 1 ] ) / h, vz = ( x[ i + 2 ] - px[ i + 2 ] ) / h;
				const ax = drag * ( wv.x - vx ), ay = - 9.81 + drag * ( wv.y - vy ), az = drag * ( wv.z - vz );
				px[ i ] = x[ i ]; px[ i + 1 ] = x[ i + 1 ]; px[ i + 2 ] = x[ i + 2 ];
				const damp = 0.992;
				x[ i ] += vx * h * damp + ax * h * h;
				x[ i + 1 ] += vy * h * damp + ay * h * h;
				x[ i + 2 ] += vz * h * damp + az * h * h;
				// the wool's own set: a sculpted drape springs back to its shape (a skin blend)
				const pull = 0.06 * ( 1.2 - f );
				x[ i ] += ( tg[ i ] - x[ i ] ) * pull; x[ i + 1 ] += ( tg[ i + 1 ] - x[ i + 1 ] ) * pull; x[ i + 2 ] += ( tg[ i + 2 ] - x[ i + 2 ] ) * pull;

			}

			for ( let it = 0; it < 6; it ++ ) {

				// links: the wool keeps its size (it does not stretch, it may bunch a little)
				for ( let l = 0, L = rest.length; l < L; l ++ ) {

					const a = links[ l * 2 ] * 3, b = links[ l * 2 + 1 ] * 3;
					const dx = x[ b ] - x[ a ], dy = x[ b + 1 ] - x[ a + 1 ], dz = x[ b + 2 ] - x[ a + 2 ];
					const d = Math.sqrt( dx * dx + dy * dy + dz * dz ) || 1e-9;
					let e = ( d - rest[ l ] ) / d;
					if ( e < 0 ) e *= 0.3; // compression is cheap for cloth
					e *= 0.5 * stiff[ l ];
					const wa = free[ links[ l * 2 ] ] < 0.02 ? 0 : 1, wb = free[ links[ l * 2 + 1 ] ] < 0.02 ? 0 : 1;
					const ws = wa + wb;
					if ( ! ws ) continue;
					const ka = 2 * e * wa / ws, kb = 2 * e * wb / ws;
					x[ a ] += dx * ka; x[ a + 1 ] += dy * ka; x[ a + 2 ] += dz * ka;
					x[ b ] -= dx * kb; x[ b + 1 ] -= dy * kb; x[ b + 2 ] -= dz * kb;

				}

				// each point only so far from where the skin puts it, then out of the body
				for ( let c = 0; c < m; c ++ ) {

					const f = free[ c ];
					if ( f < 0.02 ) continue;
					const i = c * 3;
					const R = reach * f;
					const dx = x[ i ] - tg[ i ], dy = x[ i + 1 ] - tg[ i + 1 ], dz = x[ i + 2 ] - tg[ i + 2 ];
					const d = Math.sqrt( dx * dx + dy * dy + dz * dz );
					if ( d > R ) {

						const k = R / d;
						x[ i ] = tg[ i ] + dx * k; x[ i + 1 ] = tg[ i + 1 ] + dy * k; x[ i + 2 ] = tg[ i + 2 ] + dz * k;

					}

					if ( it >= 3 ) {

						_p.set( x[ i ], x[ i + 1 ], x[ i + 2 ] );
						if ( this.caps.collide( _p, 0.012, true ) > 0 ) {

							x[ i ] = _p.x; x[ i + 1 ] = _p.y; x[ i + 2 ] = _p.z;

						}

					}

				}

			}

		}

		// the offsets, in the mesh's own (post-skinning) space
		this.toLocal.setFromMatrix4( _m.copy( this.mesh.matrixWorld ).invert() );
		const dl = this.dl;
		let worst = 0;
		for ( let c = 0; c < m; c ++ ) {

			const i = c * 3;
			_p.set( x[ i ], x[ i + 1 ], x[ i + 2 ] );
			if ( free[ c ] >= 0.02 ) worst = Math.max( worst, this.caps.depth( _p, 0.004 ) );
			_p.set( x[ i ] - tg[ i ], x[ i + 1 ] - tg[ i + 1 ], x[ i + 2 ] - tg[ i + 2 ] ).applyMatrix3( this.toLocal );
			dl[ i ] = _p.x; dl[ i + 1 ] = _p.y; dl[ i + 2 ] = _p.z;

		}

		this.maxDepth = worst;
		const out = this.disp.array, vi = this.vi, vw = this.vw;
		for ( let v = 0; v < this.n; v ++ ) {

			let ox = 0, oy = 0, oz = 0;
			for ( let k = 0; k < 4; k ++ ) {

				const w = vw[ v * 4 + k ];
				if ( ! w ) continue;
				const j = vi[ v * 4 + k ] * 3;
				ox += dl[ j ] * w; oy += dl[ j + 1 ] * w; oz += dl[ j + 2 ] * w;

			}

			out[ v * 3 ] = ox; out[ v * 3 + 1 ] = oy; out[ v * 3 + 2 ] = oz;

		}

		this.disp.needsUpdate = true;

	}

	report() {

		if ( ! this.ok ) return null;
		let sw = 0;
		for ( let c = 0; c < this.m; c ++ ) {

			const i = c * 3;
			sw = Math.max( sw, Math.hypot( this.x[ i ] - this.tg[ i ], this.x[ i + 1 ] - this.tg[ i + 1 ], this.x[ i + 2 ] - this.tg[ i + 2 ] ) );

		}

		return { particles: this.m, swing: +sw.toFixed( 3 ), depth: +this.maxDepth.toFixed( 4 ) };

	}

}
