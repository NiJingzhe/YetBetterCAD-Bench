#!/bin/bash
# Oracle: write the reference solid as the answer.
python3 -c "import gzip, shutil; shutil.copyfileobj(gzip.open('/solution/reference.step.gz'), open('/workspace/answer.step', 'wb'))"
