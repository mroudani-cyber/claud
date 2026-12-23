# The City's wall and street pictures at half their size, for the phone: python3 -I scans_small.py <from> <to>
import sys, os, json; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
Image.MAX_IMAGE_PIXELS = None; A, B = sys.argv[ 1: ]; os.makedirs( B, exist_ok=True )
def one( f ): im = Image.open( f'{ A }/{ f }' ); im.resize( ( im.width // 2, im.height // 2 ), Image.LANCZOS ).save( f'{ B }/{ f }', 'WEBP', quality=88 if '_c' in f else 90, method=4 ); return os.path.getsize( f'{ B }/{ f }' )
with ThreadPoolExecutor( 3 ) as P: print( sum( P.map( one, sorted( f for f in os.listdir( A ) if f.endswith( '.scan' ) ) ) ) >> 20, 'MB' )
j = json.load( open( f'{ A }/scan.json' ) ); j[ 'n' ] //= 2; json.dump( j, open( f'{ B }/scan.json', 'w' ) )
