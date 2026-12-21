# Downloads the animals and boat listed in animals_credits.json from the open Objaverse library into raw/animals.
import gzip, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
os.chdir( os.path.dirname( os.path.abspath( __file__ ) ) ); os.makedirs( 'raw/animals', exist_ok=True ); H = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
paths = json.loads( gzip.decompress( subprocess.run( [ 'curl', '-sfL', H + 'object-paths.json.gz' ], capture_output=True, check=True ).stdout ) ); C = json.load( open( 'animals_credits.json' ) )
def get( n ):
	f = f'raw/animals/{ n }.glb'; os.path.exists( f ) or subprocess.run( [ 'curl', '-sfL', '-o', f, H + paths[ C[ n ][ 'uid' ] ] ], check=True ); return n, os.path.getsize( f )
with ThreadPoolExecutor( 6 ) as ex: print( *ex.map( get, C ), sep='\n' )
