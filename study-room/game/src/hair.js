// Strand hair with physics.
//
// Guide strands grow from the scalp roots exported with the character. They
// are simulated every frame in world space (Verlet integration, inextensible
// segments, a per-segment shape constraint that holds the hairstyle, gravity,
// inertia from the head, a soft draught from the window) and they collide
// with the head and with capsules around the neck, chest, collarbones and
// upper arms. Thousands of child strands are interpolated between
// neighbouring guides, clumped towards the tips, and drawn as camera-facing
// ribbons a pixel or so wide.
import * as THREE from 'three/webgpu';

const NSEG = 16;
const _m = new THREE.Matrix4();
const _v = new THREE.Vector3();
const _w = new THREE.Vector3();

export class Hair {

	/**
	 * @param {THREE.Object3D} root  the character scene (contains the skinned meshes)
	 * @param {object} data          character.json 'hair' block
	 * @param {object} opts          { strands, length, color }
	 */
	constructor( root, data, opts = {} ) {

		this.root = root;
		this.data = data;
		this.strandCount = opts.strands ?? 5000;
		this.baseLength = opts.length ?? 0.42;
		this.color = new THREE.Color( opts.color ?? 0x3a2416 );
		this.enabled = true;
		this.time = 0;
		this.wind = new THREE.Vector3( 0.35, 0, 0.1 ); // from the window, m/s²-ish
		let skinned = null;
		root.traverse( ( o ) => {

			if ( o.isSkinnedMesh && ! skinned ) skinned = o;

		} );
		this.skeleton = skinned.skeleton;
		const bone = ( name ) => {

			const i = this.skeleton.bones.findIndex( ( b ) => b.name === name );
			return { bone: this.skeleton.bones[ i ], inv: this.skeleton.boneInverses[ i ] };

		};

		this.head = bone( 'head' );
		// collision shapes, re-expressed in their bones' bind space
		const E = new THREE.Matrix4().compose(
			new THREE.Vector3( ...data.ellipsoid.centre ), new THREE.Quaternion(), new THREE.Vector3( ...data.ellipsoid.radii ) );
		this.ellLocal = this.head.inv.clone().multiply( E );
		this.ellWorld = new THREE.Matrix4();
		this.ellInv = new THREE.Matrix4();
		this.capsules = data.capsules.map( ( c ) => {

			const b = bone( c.bone );
			return {
				bone: b.bone, r: c.r,
				a: new THREE.Vector3( ...c.a ).applyMatrix4( b.inv ), b: new THREE.Vector3( ...c.b ).applyMatrix4( b.inv ),
				wa: new THREE.Vector3(), wb: new THREE.Vector3(),
				modelA: new THREE.Vector3( ...c.a ), modelB: new THREE.Vector3( ...c.b ),
			};

		} );
		this.groom();
		this.buildChildren();
		this.mesh = this.buildMesh();
		this.reset();

	}

	// ------------------------------------------------------------------ groom
	// Shape the rest pose in model space: grow each guide along its root
	// normal, comb it back off the face, and let it settle under gravity over
	// the head and shoulders. The settled shape is the style the simulation
	// holds the hair towards.
	groom() {

		const roots = this.data.roots;
		const G = roots.length;
		const e = this.data.ellipsoid;
		const C = new THREE.Vector3( ...e.centre );
		const R = new THREE.Vector3( ...e.radii );
		this.guideCount = G;
		this.rootModel = new Float32Array( G * 3 );
		this.normalModel = new Float32Array( G * 3 );
		this.segLen = new Float32Array( G );
		const rest = new Float32Array( G * ( NSEG + 1 ) * 3 );
		const prev = new Float32Array( G * ( NSEG + 1 ) * 3 );
		const rnd = mulberry( 7 );
		for ( let g = 0; g < G; g ++ ) {

			const [ x, y, z, nx, ny, nz ] = roots[ g ];
			this.rootModel.set( [ x, y, z ], g * 3 );
			this.normalModel.set( [ nx, ny, nz ], g * 3 );
			const d = _v.set( x - C.x, y - C.y, z - C.z ).normalize();
			const back = Math.max( 0, - d.z );
			// longer at the back, a little shorter over the temples
			const L = this.baseLength * ( 0.82 + 0.28 * back ) * ( 0.92 + 0.16 * rnd() );
			this.segLen[ g ] = L / NSEG;
			for ( let i = 0; i <= NSEG; i ++ ) {

				const o = ( g * ( NSEG + 1 ) + i ) * 3;
				rest[ o ] = prev[ o ] = x + nx * this.segLen[ g ] * i;
				rest[ o + 1 ] = prev[ o + 1 ] = y + ny * this.segLen[ g ] * i;
				rest[ o + 2 ] = prev[ o + 2 ] = z + nz * this.segLen[ g ] * i;

			}

		}

		// settle: gravity, a comb that sweeps front and top hair backwards and
		// a little to the side of a centre parting, and collisions
		const ellM = new THREE.Matrix4().compose( C, new THREE.Quaternion(), R );
		const ellInv = ellM.clone().invert();
		const caps = this.capsules.map( ( c ) => ( { wa: c.modelA, wb: c.modelB, r: c.r } ) );
		const dt = 1 / 60;
		for ( let it = 0; it < 240; it ++ ) {

			for ( let g = 0; g < G; g ++ ) {

				const ox = rest[ g * ( NSEG + 1 ) * 3 ] - C.x;
				const oz = rest[ g * ( NSEG + 1 ) * 3 + 2 ] - C.z;
				const front = Math.max( 0, oz / R.z + 0.25 );
				const side = Math.sign( ox ) || 1;
				for ( let i = 1; i <= NSEG; i ++ ) {

					const o = ( g * ( NSEG + 1 ) + i ) * 3;
					const t = i / NSEG;
					const comb = it < 160 ? ( 1 - t ) * 2.5 : 0;
					const ax = side * comb * ( 0.25 + 0.6 * front );
					const ay = - 9.8;
					const az = - comb * ( 1 + 2 * front );
					for ( let k = 0; k < 3; k ++ ) {

						const v = ( rest[ o + k ] - prev[ o + k ] ) * 0.9;
						prev[ o + k ] = rest[ o + k ];
						rest[ o + k ] += v + [ ax, ay, az ][ k ] * dt * dt;

					}

				}

				this.constrainStrand( rest, g, ( i, p ) => {

					collideEllipsoid( p, ellM, ellInv );
					for ( const c of caps ) collideCapsule( p, c.wa, c.wb, c.r );

				}, null );

			}

		}

		// the style, in head bone space
		this.restLocal = new Float32Array( rest.length );
		const inv = this.head.inv;
		for ( let p = 0; p < rest.length; p += 3 ) {

			_v.fromArray( rest, p ).applyMatrix4( inv ).toArray( this.restLocal, p );

		}

		// unit segment directions of the style in head space
		this.restDir = new Float32Array( rest.length );
		for ( let g = 0; g < G; g ++ ) for ( let i = 1; i <= NSEG; i ++ ) {

			const o = ( g * ( NSEG + 1 ) + i ) * 3;
			_v.fromArray( this.restLocal, o ).sub( _w.fromArray( this.restLocal, o - 3 ) ).normalize().toArray( this.restDir, o );

		}

		this.pos = new Float32Array( rest.length );
		this.prev = new Float32Array( rest.length );

	}

	// inextensible segments (follow-the-leader), then collisions per particle
	constrainStrand( P, g, collide, pinned ) {

		const L = this.segLen[ g ];
		for ( let i = 1; i <= NSEG; i ++ ) {

			const o = ( g * ( NSEG + 1 ) + i ) * 3;
			if ( collide ) {

				_v.fromArray( P, o );
				collide( i, _v );
				_v.toArray( P, o );

			}

			const dx = P[ o ] - P[ o - 3 ], dy = P[ o + 1 ] - P[ o - 2 ], dz = P[ o + 2 ] - P[ o - 1 ];
			const d = Math.hypot( dx, dy, dz ) || 1;
			const s = L / d;
			P[ o ] = P[ o - 3 ] + dx * s;
			P[ o + 1 ] = P[ o - 2 ] + dy * s;
			P[ o + 2 ] = P[ o - 1 ] + dz * s;

		}

	}

	// ------------------------------------------------------------------ children
	buildChildren() {

		const G = this.guideCount;
		const N = this.strandCount;
		const rnd = mulberry( 11 );
		// three nearest neighbours of each guide root
		const near = [];
		for ( let g = 0; g < G; g ++ ) {

			const d = [];
			for ( let h = 0; h < G; h ++ ) if ( h !== g ) {

				d.push( [ ( this.rootModel[ g * 3 ] - this.rootModel[ h * 3 ] ) ** 2 + ( this.rootModel[ g * 3 + 1 ] - this.rootModel[ h * 3 + 1 ] ) ** 2 + ( this.rootModel[ g * 3 + 2 ] - this.rootModel[ h * 3 + 2 ] ) ** 2, h ] );

			}

			d.sort( ( a, b ) => a[ 0 ] - b[ 0 ] );
			near.push( d.slice( 0, 4 ).map( ( x ) => x[ 1 ] ) );

		}

		this.cg = new Uint16Array( N * 3 );
		this.cw = new Float32Array( N * 3 );
		this.clump = new Float32Array( N );
		this.tint = new Float32Array( N );
		this.width = new Float32Array( N );
		this.lenScale = new Float32Array( N );
		for ( let c = 0; c < N; c ++ ) {

			const a = Math.floor( rnd() * G );
			const nb = near[ a ];
			const b = nb[ Math.floor( rnd() * 2 ) ];
			const d = nb[ 2 + Math.floor( rnd() * 2 ) ];
			let u = rnd(), v = rnd();
			if ( u + v > 1 ) {

				u = 1 - u;
				v = 1 - v;

			}

			this.cg.set( [ a, b, d ], c * 3 );
			this.cw.set( [ 1 - u - v, u, v ], c * 3 );
			this.clump[ c ] = 0.35 + 0.5 * rnd();
			this.tint[ c ] = 0.75 + 0.5 * rnd();
			this.width[ c ] = 0.00011 + 0.00007 * rnd();
			this.lenScale[ c ] = 0.82 + 0.18 * rnd();

		}

	}

	buildMesh() {

		const N = this.strandCount;
		const V = ( NSEG + 1 ) * 2;
		const geo = new THREE.BufferGeometry();
		this.aPos = new THREE.BufferAttribute( new Float32Array( N * V * 3 ), 3 ).setUsage( THREE.DynamicDrawUsage );
		this.aNor = new THREE.BufferAttribute( new Float32Array( N * V * 3 ), 3 ).setUsage( THREE.DynamicDrawUsage );
		const col = new Float32Array( N * V * 3 );
		const idx = new Uint32Array( N * NSEG * 6 );
		let k = 0;
		for ( let c = 0; c < N; c ++ ) {

			const base = c * V;
			for ( let i = 0; i < NSEG; i ++ ) {

				const a = base + i * 2;
				idx.set( [ a, a + 1, a + 2, a + 1, a + 3, a + 2 ], k );
				k += 6;

			}

			// a little darker at the root, lighter and warmer towards the ends
			for ( let i = 0; i <= NSEG; i ++ ) {

				const t = i / NSEG;
				const s = this.tint[ c ] * ( 0.7 + 0.45 * t );
				for ( let j = 0; j < 2; j ++ ) {

					const o = ( base + i * 2 + j ) * 3;
					col[ o ] = this.color.r * s * ( 1 + 0.08 * t );
					col[ o + 1 ] = this.color.g * s;
					col[ o + 2 ] = this.color.b * s * ( 1 - 0.1 * t );

				}

			}

		}

		geo.setAttribute( 'position', this.aPos );
		geo.setAttribute( 'normal', this.aNor );
		geo.setAttribute( 'color', new THREE.BufferAttribute( col, 3 ) );
		geo.setIndex( new THREE.BufferAttribute( idx, 1 ) );
		geo.boundingSphere = new THREE.Sphere( new THREE.Vector3(), 1e3 );
		const mat = new THREE.MeshPhysicalMaterial( {
			color: 0xffffff, vertexColors: true, roughness: 0.42, metalness: 0,
			sheen: 0.7, sheenRoughness: 0.35, sheenColor: new THREE.Color( 0x8a6040 ),
			specularIntensity: 0.6, side: THREE.DoubleSide,
		} );
		const mesh = new THREE.Mesh( geo, mat );
		mesh.name = 'hair_strands';
		mesh.frustumCulled = false;
		mesh.castShadow = true;
		mesh.receiveShadow = true;
		return mesh;

	}

	// ------------------------------------------------------------------ simulation
	updateFrames() {

		this.head.bone.updateWorldMatrix( true, false );
		this.headWorld = this.head.bone.matrixWorld;
		this.headRot = new THREE.Matrix3().setFromMatrix4( this.headWorld );
		this.ellWorld.multiplyMatrices( this.headWorld, this.ellLocal );
		this.ellInv.copy( this.ellWorld ).invert();
		for ( const c of this.capsules ) {

			c.wa.copy( c.a ).applyMatrix4( c.bone.matrixWorld );
			c.wb.copy( c.b ).applyMatrix4( c.bone.matrixWorld );

		}

	}

	// put every guide in its styled shape on the current head
	reset() {

		this.updateFrames();
		for ( let p = 0; p < this.restLocal.length; p += 3 ) {

			_v.fromArray( this.restLocal, p ).applyMatrix4( this.headWorld ).toArray( this.pos, p );

		}

		this.prev.set( this.pos );
		this.lastRoot = new THREE.Vector3().setFromMatrixPosition( this.headWorld );

	}

	update( dt ) {

		if ( ! this.enabled ) return;
		this.updateFrames();
		const headPos = _w.setFromMatrixPosition( this.headWorld );
		if ( headPos.distanceTo( this.lastRoot ) > 0.6 || dt <= 0 ) {

			if ( dt > 0 ) this.reset();
			this.writeMesh();
			return;

		}

		this.lastRoot.copy( headPos );
		this.time += dt;
		const steps = 2;
		const h = Math.min( dt, 1 / 30 ) / steps;
		for ( let s = 0; s < steps; s ++ ) this.step( h );
		this.writeMesh();

	}

	step( h ) {

		const G = this.guideCount;
		const P = this.pos, Q = this.prev;
		const t = this.time;
		const hm = this.headWorld;
		const R = this.headRot.elements;
		const caps = this.capsules;
		const ell = this.ellWorld, ellInv = this.ellInv;
		const gust = 0.6 + 0.4 * Math.sin( t * 0.7 ) * Math.sin( t * 1.9 + 1 );
		const collide = ( i, p ) => {

			collideEllipsoid( p, ell, ellInv );
			for ( let c = 0; c < caps.length; c ++ ) collideCapsule( p, caps[ c ].wa, caps[ c ].wb, caps[ c ].r );

		};

		for ( let g = 0; g < G; g ++ ) {

			const base = g * ( NSEG + 1 ) * 3;
			// the root and the first segment ride with the scalp
			for ( let i = 0; i <= 1; i ++ ) {

				const o = base + i * 3;
				_v.fromArray( this.restLocal, o ).applyMatrix4( hm );
				Q[ o ] = P[ o ];
				Q[ o + 1 ] = P[ o + 1 ];
				Q[ o + 2 ] = P[ o + 2 ];
				_v.toArray( P, o );

			}

			const L = this.segLen[ g ];
			for ( let i = 2; i <= NSEG; i ++ ) {

				const o = base + i * 3;
				const tt = i / NSEG;
				const ph = g * 0.37 + i * 0.2;
				const wx = this.wind.x * gust * ( 0.6 + 0.4 * Math.sin( t * 3.1 + ph ) ) * tt;
				const wz = this.wind.z * gust * Math.sin( t * 2.3 + ph ) * tt;
				const damp = 0.035;
				const x = P[ o ], y = P[ o + 1 ], z = P[ o + 2 ];
				P[ o ] += ( x - Q[ o ] ) * ( 1 - damp ) + wx * h * h;
				P[ o + 1 ] += ( y - Q[ o + 1 ] ) * ( 1 - damp ) - 9.8 * h * h;
				P[ o + 2 ] += ( z - Q[ o + 2 ] ) * ( 1 - damp ) + wz * h * h;
				Q[ o ] = x;
				Q[ o + 1 ] = y;
				Q[ o + 2 ] = z;
				// shape: pull towards the styled direction from the previous particle
				const k = 0.32 * ( 1 - tt ) ** 1.6 + 0.012;
				const d0 = this.restDir[ o ], d1 = this.restDir[ o + 1 ], d2 = this.restDir[ o + 2 ];
				const tx = P[ o - 3 ] + ( R[ 0 ] * d0 + R[ 3 ] * d1 + R[ 6 ] * d2 ) * L;
				const ty = P[ o - 2 ] + ( R[ 1 ] * d0 + R[ 4 ] * d1 + R[ 7 ] * d2 ) * L;
				const tz = P[ o - 1 ] + ( R[ 2 ] * d0 + R[ 5 ] * d1 + R[ 8 ] * d2 ) * L;
				P[ o ] += ( tx - P[ o ] ) * k;
				P[ o + 1 ] += ( ty - P[ o + 1 ] ) * k;
				P[ o + 2 ] += ( tz - P[ o + 2 ] ) * k;

			}

			this.constrainStrand( P, g, collide );
			// keep the velocity the constraints removed from running away
			for ( let i = 2; i <= NSEG; i ++ ) {

				const o = base + i * 3;
				for ( let j = 0; j < 3; j ++ ) {

					const v = P[ o + j ] - Q[ o + j ];
					if ( v > 0.05 ) Q[ o + j ] = P[ o + j ] - 0.05;
					else if ( v < - 0.05 ) Q[ o + j ] = P[ o + j ] + 0.05;

				}

			}

		}

	}

	// ------------------------------------------------------------------ drawing
	setViewer( camera, pixelAngle ) {

		this.eye = camera.position;
		this.pixelAngle = pixelAngle; // radians per pixel

	}

	writeMesh() {

		const N = this.strandCount;
		const P = this.pos;
		const pos = this.aPos.array, nor = this.aNor.array;
		const eye = this.eye || _w.set( 0, 1.6, 3 );
		const pa = this.pixelAngle || 0.001;
		const pts = new Float32Array( ( NSEG + 1 ) * 3 );
		for ( let c = 0; c < N; c ++ ) {

			const ga = this.cg[ c * 3 ], gb = this.cg[ c * 3 + 1 ], gc = this.cg[ c * 3 + 2 ];
			const wa = this.cw[ c * 3 ], wb = this.cw[ c * 3 + 1 ], wc = this.cw[ c * 3 + 2 ];
			const oa = ga * ( NSEG + 1 ) * 3, ob = gb * ( NSEG + 1 ) * 3, oc = gc * ( NSEG + 1 ) * 3;
			const cl = this.clump[ c ];
			const ls = this.lenScale[ c ];
			for ( let i = 0; i <= NSEG; i ++ ) {

				// a shorter strand samples its guides only up to its length
				const s = i * ls;
				const i0 = Math.min( NSEG - 1, Math.floor( s ) ), f = s - i0;
				const t = i / NSEG;
				const toward = cl * t * t; // clump onto the main guide near the tips
				for ( let j = 0; j < 3; j ++ ) {

					const A = P[ oa + i0 * 3 + j ] * ( 1 - f ) + P[ oa + i0 * 3 + 3 + j ] * f;
					const B = P[ ob + i0 * 3 + j ] * ( 1 - f ) + P[ ob + i0 * 3 + 3 + j ] * f;
					const C = P[ oc + i0 * 3 + j ] * ( 1 - f ) + P[ oc + i0 * 3 + 3 + j ] * f;
					const mix = wa * A + wb * B + wc * C;
					pts[ i * 3 + j ] = mix + ( A - mix ) * toward;

				}

			}

			const base = c * ( NSEG + 1 ) * 2 * 3;
			const ex = eye.x - pts[ 0 ], ey = eye.y - pts[ 1 ], ez = eye.z - pts[ 2 ];
			const dist = Math.hypot( ex, ey, ez );
			// never thinner than ~0.7 px, so the hair reads as a mass at a distance
			const w0 = Math.max( this.width[ c ], dist * pa * 0.7 );
			for ( let i = 0; i <= NSEG; i ++ ) {

				const o = i * 3;
				const a = Math.max( 0, i - 1 ) * 3, b = Math.min( NSEG, i + 1 ) * 3;
				let tx = pts[ b ] - pts[ a ], ty = pts[ b + 1 ] - pts[ a + 1 ], tz = pts[ b + 2 ] - pts[ a + 2 ];
				const tl = Math.hypot( tx, ty, tz ) || 1;
				tx /= tl;
				ty /= tl;
				tz /= tl;
				const vx = eye.x - pts[ o ], vy = eye.y - pts[ o + 1 ], vz = eye.z - pts[ o + 2 ];
				// side = tangent x view
				let sx = ty * vz - tz * vy, sy = tz * vx - tx * vz, sz = tx * vy - ty * vx;
				const sl = Math.hypot( sx, sy, sz ) || 1;
				const w = w0 * ( 1 - 0.6 * ( i / NSEG ) ) * 0.5 / sl;
				sx *= w;
				sy *= w;
				sz *= w;
				// normal: across the strand, facing the eye (side x tangent)
				let nx = sy * tz - sz * ty, ny = sz * tx - sx * tz, nz = sx * ty - sy * tx;
				const nl = Math.hypot( nx, ny, nz ) || 1;
				nx /= nl;
				ny /= nl;
				nz /= nl;
				const v = base + i * 6;
				pos[ v ] = pts[ o ] - sx;
				pos[ v + 1 ] = pts[ o + 1 ] - sy;
				pos[ v + 2 ] = pts[ o + 2 ] - sz;
				pos[ v + 3 ] = pts[ o ] + sx;
				pos[ v + 4 ] = pts[ o + 1 ] + sy;
				pos[ v + 5 ] = pts[ o + 2 ] + sz;
				nor[ v ] = nor[ v + 3 ] = nx;
				nor[ v + 1 ] = nor[ v + 4 ] = ny;
				nor[ v + 2 ] = nor[ v + 5 ] = nz;

			}

		}

		this.aPos.needsUpdate = true;
		this.aNor.needsUpdate = true;

	}

	dispose() {

		this.mesh.geometry.dispose();
		this.mesh.material.dispose();

	}

}

// ------------------------------------------------------------------ collisions
function collideEllipsoid( p, M, Minv ) {

	const x = p.x, y = p.y, z = p.z;
	const e = Minv.elements;
	const lx = e[ 0 ] * x + e[ 4 ] * y + e[ 8 ] * z + e[ 12 ];
	const ly = e[ 1 ] * x + e[ 5 ] * y + e[ 9 ] * z + e[ 13 ];
	const lz = e[ 2 ] * x + e[ 6 ] * y + e[ 10 ] * z + e[ 14 ];
	const d = Math.hypot( lx, ly, lz );
	if ( d >= 1 || d === 0 ) return;
	const m = M.elements;
	const ux = lx / d, uy = ly / d, uz = lz / d;
	p.x = m[ 0 ] * ux + m[ 4 ] * uy + m[ 8 ] * uz + m[ 12 ];
	p.y = m[ 1 ] * ux + m[ 5 ] * uy + m[ 9 ] * uz + m[ 13 ];
	p.z = m[ 2 ] * ux + m[ 6 ] * uy + m[ 10 ] * uz + m[ 14 ];

}

function collideCapsule( p, a, b, r ) {

	const abx = b.x - a.x, aby = b.y - a.y, abz = b.z - a.z;
	const t = Math.max( 0, Math.min( 1, ( ( p.x - a.x ) * abx + ( p.y - a.y ) * aby + ( p.z - a.z ) * abz ) / ( abx * abx + aby * aby + abz * abz ) ) );
	const cx = a.x + abx * t, cy = a.y + aby * t, cz = a.z + abz * t;
	const dx = p.x - cx, dy = p.y - cy, dz = p.z - cz;
	const d = Math.hypot( dx, dy, dz );
	if ( d >= r || d === 0 ) return;
	const s = r / d;
	p.x = cx + dx * s;
	p.y = cy + dy * s;
	p.z = cz + dz * s;

}

function mulberry( a ) {

	return () => {

		a |= 0;
		a = a + 0x6D2B79F5 | 0;
		let t = Math.imul( a ^ a >>> 15, 1 | a );
		t = t + Math.imul( t ^ t >>> 7, 61 | t ) ^ t;
		return ( ( t ^ t >>> 14 ) >>> 0 ) / 4294967296;

	};

}
