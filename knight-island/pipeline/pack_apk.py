# pack_apk.py in.apk out.apk : zips the textures inside an exported APK (Godot stores them flat). Nothing is lost. Align and sign afterwards.
import sys, zipfile
src, dst = zipfile.ZipFile( sys.argv[ 1 ] ), zipfile.ZipFile( sys.argv[ 2 ], 'w', allowZip64 = False )
for i in src.infolist():
    if i.filename.startswith( 'META-INF/' ) and i.filename.endswith( ( '.SF', '.RSA', '.MF' ) ): continue
    o = zipfile.ZipInfo( i.filename, i.date_time ); o.external_attr = i.external_attr; o.compress_type = zipfile.ZIP_DEFLATED if i.filename.endswith( '.ctex' ) else i.compress_type
    dst.writestr( o, src.read( i ), compresslevel = 9 if o.compress_type else None )
dst.close()
