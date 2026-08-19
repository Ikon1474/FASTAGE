import os,re,time,asyncio,requests as req,logging,flask.cli
from dotenv import load_dotenv
from flask import Flask,request,jsonify
from bs4 import BeautifulSoup
from cloakbrowser import launch_async

load_dotenv()
flask.cli.show_server_banner=lambda*a,**kw:None
logging.getLogger('werkzeug').setLevel(logging.ERROR)
app=Flask(__name__)

def solve(sk,u):
 p={"key":os.environ.get("TWOCAPTCHA_API_KEY"),"method":"userrecaptcha","googlekey":sk,"pageurl":u,"invisible":1,"json":1}
 try:
  r=req.post("http://2captcha.com/in.php",data=p,timeout=30).json()
  if r.get("status")!=1:return None
  c=r["request"]
 except:return None
 for _ in range(40):
  time.sleep(5)
  try:
   r=req.get("http://2captcha.com/res.php",params={"key":p["key"],"action":"get","id":c,"json":1},timeout=30).json()
   if r.get("status")==1:return r["request"]
   if "CAPCHA_NOT_READY" not in str(r.get("request","")):return None
  except:continue
 return None

def parse(h):
 s=BeautifulSoup(h,"html.parser")
 t=s.find("table",class_="table")
 if not t:
  for x in s.find_all("table"):
   if any(k in x.get_text() for k in["Owner Name","Fastag","VR Number","Brand Name"]):t=x;break
 if not t:return{"success":False,"error":"No FASTag data found"}
 r={}
 for row in t.find_all("tr"):
  c=row.find_all("td")
  if len(c)>=2:
   k=c[0].get_text(strip=True).rstrip(": ")
   v=c[1].get_text(strip=True)
   if k and v:r[k]=v
 hd=s.find("h2",class_="h5")
 vn=None
 if hd:
  m=re.search(r"FASTag Information\s*-\s*(\S+)",hd.get_text())
  if m:vn=m.group(1)
 return{
  "success":True,
  "vehicle_number":vn or r.get("VR Number",""),
  "data":{
   "fastag_active_status":r.get("Fastag Active Status",""),
   "last_update_time":r.get("Last Update Fastag Time",""),
   "vr_number":r.get("VR Number",""),
   "owner_name":r.get("Owner Name",""),
   "brand_name":r.get("Brand Name",""),
   "wheel_count":r.get("Wheel Count",""),
   "model_name":r.get("Model Name",""),
   "provider_name":r.get("Provider Name",""),
   "biller_id":r.get("Biller ID",""),
   "npci_bank_id":r.get("NPCI Bank ID",""),
   "vendor_id":r.get("Vendor ID",""),
   "min_max_amount":r.get("Min-Max Amount",""),
   "fastag_balance":r.get("Fastag Balance",""),
   "fastag_message":r.get("Fastag Meesage",r.get("Fastag Message","")),
   "balance_last_update":r.get("Fastag Balance Last Update",""),
   "fastag_status":r.get("Fastag Status",""),
   "blacklisted_support_number":r.get("Blacklisted Support Number",""),
   "bank_down_message":r.get("Bank Down Message",""),
   "my_fastag_active_status":r.get("My Fastag Active Status","")
  },
  "raw_data":r
 }

async def query(vn):
 v=vn.upper().replace(" ","")
 if not re.match(r"^[A-Z]{2}\d{1,2}[A-Z]{0,3}\d{1,4}$",v):return{"success":False,"error":"Invalid vehicle number"}
 t0=time.time()
 b=await launch_async(headless=True,humanize=True)
 try:
  p=await b.new_page()
  for pat in["*googlesyndication.com*","*googleadservices.com*","*doubleclick.net*","*adsbygoogle*","*google-analytics.com*","*googletagmanager.com*","*facebook.net*","*facebook.com/tr*","*connect.facebook*","*analytics*","*adservice*","*pagead*","*adsense*"]:
   await p.route(pat,lambda r:r.abort())
  await p.goto("https://know.vehicledetail.info/fastag-enquiry/",wait_until="load",timeout=60000)
  await p.evaluate("""
   () => {
    window.setResponse = function(res) {
     const c = document.getElementById('captcha-response');
     const g = document.getElementById('g-recaptcha-response');
     if(c)c.value = res;
     if(g)g.value = res;
     isRecaptchaCompleted = true;
     const f = document.getElementById('vehicle-form');
     if(f) {
      if(!f.querySelector('input[type="hidden"][name="submit"]')) {
       const h = document.createElement('input');h.type='hidden';h.name='submit';h.value='Enquiry';f.appendChild(h);
      }
      HTMLFormElement.prototype.submit.call(f);
     }
    };
   }
  """)
  await asyncio.sleep(2)
  await p.evaluate(f"document.getElementById('vehicle-number').value = '{v}'")
  await asyncio.sleep(1)
  tok=solve("6LdeohAhAAAAAPFMi_JrG3sTQOfKAPjTuhKK266n","https://know.vehicledetail.info/fastag-enquiry/")
  if not tok:return{"success":False,"error":"Captcha solve failed"}
  await p.evaluate(f"window.setResponse('{tok}')")
  try:await p.wait_for_load_state("networkidle",timeout=15000)
  except:pass
  await asyncio.sleep(5)
  html=await p.content()
  res=parse(html)
  res["query_time_seconds"]=round(time.time()-t0,2)
  return res
 except Exception as e:return{"success":False,"error":str(e),"query_time_seconds":round(time.time()-t0,2)}
 finally:await b.close()

@app.route("/api/fastag",methods=["GET","POST"])
def fastag_enquiry():
 if request.method=="POST":vn=(request.get_json(silent=True)or{}).get("vehicle_number","").strip()
 else:vn=request.args.get("vehicle","").strip()
 if not vn:return jsonify({"success":False,"error":"Missing vehicle_number"}),400
 res=asyncio.run(query(vn))
 return jsonify(res),200 if res.get("success") else 500

if __name__=="__main__":
 app.run(host=os.environ.get("API_HOST","0.0.0.0"),port=int(os.environ.get("API_PORT",5000)),debug=False)
