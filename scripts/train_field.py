"""Train a small second classifier over frozen MobileNet scores using PlantDoc train only."""
from pathlib import Path
import hashlib, io, json, sys
import numpy as np
from PIL import Image, ImageOps
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from backend.leaf import model, ROOT

folder = Path(sys.argv[1])
tree = json.loads((folder/'tree.json').read_text())
test = {a['sha'] for a in tree['tree'] if a['path'].startswith('test/')}
train = {a['sha'] for a in tree['tree'] if a['path'].startswith('train/')} - test
features, labels, seen = [], [], set()
for f in sorted(folder.glob('*.jpg')):
    label, sha = f.stem.split('-')
    data = f.read_bytes()
    assert sha in train and hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()==sha
    if sha in seen: continue
    seen.add(sha)
    try:
        with Image.open(io.BytesIO(data)) as img:
            if min(img.size)<96 or img.width*img.height>16000000: continue
            a = ImageOps.fit(ImageOps.exif_transpose(img).convert('RGB'),(256,256),Image.Resampling.BILINEAR)
            p = np.asarray(a.crop((16,16,240,240)),dtype=np.float32)
    except OSError: continue
    batch=np.stack([p,p[:,::-1]]).transpose(0,3,1,2)/127.5-1
    features.append(model().run(None,{'pixel_values':batch})[0].mean(0))
    labels.append(int(label))
x,y=np.array(features),np.array(labels)
a,b,c,d=train_test_split(x,y,stratify=y,test_size=.25,random_state=42)
scaler=StandardScaler().fit(a)
clf=LogisticRegression(C=.15,max_iter=500).fit(scaler.transform(a),c)
pred=clf.predict(scaler.transform(b))
print('train,validation,base correct,adapter correct',len(a),len(b),sum(b.argmax(1)==d),sum(pred==d))
scaler.fit(x)
clf.fit(scaler.transform(x),y)
w=clf.coef_/scaler.scale_
artifact=dict(revision=tree['sha'],samples=len(y),classes=clf.classes_.tolist(),weights=w.round(7).tolist(),
              bias=(clf.intercept_-w@scaler.mean_).round(7).tolist())
(ROOT/'field.json').write_text(json.dumps(artifact,separators=(',',':'))+'\n')
