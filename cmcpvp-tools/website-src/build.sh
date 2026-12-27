#!/bin/sh
# bundles every library the site uses into one file:  NM=path/to/node_modules sh build.sh
cd "$(dirname "$0")"; NM=${NM:-./node_modules}
NODE_PATH=$NM $NM/.bin/esbuild vendor.js --bundle --minify --format=iife --outfile=../website/assets/vendor.js
