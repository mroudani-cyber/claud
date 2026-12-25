#!/bin/bash
# resumable: finished frames are skipped
cd "$(dirname "$0")"; ./run_b.sh >> out/qB.log 2>&1 & ./run_a.sh >> out/qA.log 2>&1 & wait
