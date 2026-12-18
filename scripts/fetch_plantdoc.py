import subprocess,concurrent.futures,json,random,pathlib,urllib.parse
def download(url,f):
 return subprocess.run(['curl','-fsSL','--max-time','30','--retry','1',url,'-o',f],stderr=subprocess.DEVNULL).returncode==0
if not pathlib.Path('tree.json').exists():download('https://api.github.com/repos/pratikkayal/PlantDoc-Dataset/git/trees/5467f6012d78d1c446145d5f582da6096f852ae8?recursive=1','tree.json')
tree=json.load(open('tree.json'))
crops=['Apple Scab Leaf','Apple leaf','Apple rust leaf','Bell_pepper leaf spot','Bell_pepper leaf','Blueberry leaf','Cherry leaf','Corn Gray leaf spot','Corn leaf blight','Corn rust leaf','Peach leaf','Potato leaf early blight','Potato leaf late blight','Raspberry leaf','Soyabean leaf','Squash Powdery mildew leaf','Strawberry leaf','Tomato Early blight leaf','Tomato Septoria leaf spot','Tomato leaf bacterial spot','Tomato leaf late blight','Tomato leaf mosaic virus','Tomato leaf yellow virus','Tomato leaf','Tomato mold leaf','grape leaf black rot','grape leaf']
test={a['sha'] for a in tree['tree'] if a['path'].startswith('test/')}
rows=[]
for c,y in zip(crops,[0,3,2,18,19,4,6,7,9,8,17,20,21,23,24,25,27,29,32,28,30,36,35,37,31,11,14]):
 items=[a for a in tree['tree'] if a['path'].startswith('train/'+c+'/') and a['path'].lower().endswith(('.jpg','.jpeg','.png')) and a['sha'] not in test and a['size']<850000]
 random.Random(42).shuffle(items)
 rows.extend([(i,y,a) for i,a in enumerate(items[:18])])
def fetch(row):
 i,y,a=row
 dest=pathlib.Path(f"{y}-{a['sha']}.jpg")
 return dest.exists() or download('https://raw.githubusercontent.com/pratikkayal/PlantDoc-Dataset/'+tree['sha']+'/'+urllib.parse.quote(a['path']),dest)
print(len(rows),tree['sha'],flush=True)
with concurrent.futures.ThreadPoolExecutor(12) as pool:print(sum(pool.map(fetch,sorted(rows))))
