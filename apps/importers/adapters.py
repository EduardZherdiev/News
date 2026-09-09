from dataclasses import dataclass
from datetime import datetime
from urllib.request import Request,urlopen
import xml.etree.ElementTree as ET
@dataclass
class FeedEntry: external_id:str; title:str; url:str; summary:str=""; published_at:datetime|None=None
class FeedAdapter:
 def __init__(self,timeout=10,max_bytes=2_000_000): self.timeout=timeout; self.max_bytes=max_bytes
 def fetch(self,url):
  req=Request(url,headers={"User-Agent":"CityNewsPortal/1.0"}); response=urlopen(req,timeout=self.timeout); data=response.read(self.max_bytes+1)
  if len(data)>self.max_bytes: raise ValueError("Розмір стрічки перевищує дозволений ліміт.")
  root=ET.fromstring(data); entries=[]
  for item in root.findall(".//item")+root.findall(".//{http://www.w3.org/2005/Atom}entry"):
   def text(name): return (item.findtext(name) or item.findtext("{http://www.w3.org/2005/Atom}"+name) or "").strip()
   link=item.find("{http://www.w3.org/2005/Atom}link"); link_url=(link.get("href") if link is not None else text("link"))
   ident=text("guid") or text("id") or link_url; entries.append(FeedEntry(ident,text("title"),link_url,text("description") or text("summary")))
  return entries
