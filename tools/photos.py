"""Downloads every photo used on the site into assets/photos.
Record of sources: u = Unsplash photo id, p = Pexels photo id (both licences allow free commercial use).
Run: python3 tools/photos.py            (only fetches what is missing)
To use your own picture, save it over the file of the same name in assets/photos."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','photos')
# name: source id, optional vertical crop position (0 top, 1 bottom) for covers cut from tall photos
S={
'dubai':['u1512453979798-5ea266f8880c','p5075318','p8003128','u1518684079-3c830dcef090','p4727408'],
'sri-lanka':['u1566296314736-6eaac1ca0cb9','u1588598198321-9735fd52455b','p2187230','p11496553'],
'maldives':['u1514282401047-d79a71a590e8','u1573843981267-be1999ff37cd','u1540202404-a2f29016b523','u1544550581-5f7ceaf7f992'],
'thailand':['p1031659','u1506665531195-3566af2b4dfa','p28902196','p17319023','u1552465011-b4e21bf6e79a','p28969346'],
'bali':['u1537996194471-e657df975ab4','u1573790387438-4da905039392','u1518548419970-58e3b4079ab2','u1555400038-63f5ba517a47'],
'vietnam':['u1528127269322-539801943592','p92090','u1583417319070-4a69db38a482','u1559592413-7cec4d0cae2b','p235925','p1313814','u1557750255-c76072a7aad1'],
'singapore':['u1525625293386-3f8f99389edd','p3939421','p9094716','p777059'],
'philippines':['p68493','p5329069','p1076240','p15881766','p35646946'],
'azerbaijan-georgia':['p4916521','p7805616','u1565008576549-57569a49371d','p18113804','p1280841'],
'mauritius-madagascar':['p17937827','p32265190','p7744992','p33636109','p3703465'],
'bhutan':['u1578556881786-851d4b79cb73','p33296797','p20724436'],
'rajasthan':['u1477587458883-47145ed94245','p7323438@.62','p17831363','u1599661046289-e31897846e41','p4115505','p797824','p35266292'],
'leh-ladakh':['p14477905','p6576275','u1581793745862-99fde7fa73d2','p30743691','p17033858','p5015007'],
'kashmir':['u1595815771614-ade9d652a65d','p41016017','p30456053','p12750077','p35672517'],
'sikkim':['p20397970','p11812531'],
'sikkim-darjeeling':['p30778935','p33718524','p33778234'],
'north-east':['p27786369','p30123385@.55','p11464751@.45','p10410759','p34182421'],
'kerala':['u1602216056096-3b40cc0c9944','p10229156','p22644810','u1593693397690-362cb9666fc2'],
'temple-tour':['u1582510003544-4d00b7f74220','p34437600','p33965117','p14052416'],
'uttarakhand':['p38836923','p1036914','p15031440','p17004229','p16660010','p19271393'],
'karnataka':['p5480518','p14838876','p4134644','p16253137','p12299356','p18331785'],
'pench':['p34050616','p9954331'],
'kanha':['p30763104','p10983165'],
'bandhavgarh':['p20441682','p15090508'],
'ranthambore':['p32588289','p30889519'],
'kali-dandeli':['p7867206','p1732280','p18439672'],
'bastar':['p2014806'],
}
# captions, in the same order as the photos above
C={
'dubai':['Downtown Dubai','Sheikh Zayed Grand Mosque, Abu Dhabi','Camels in the desert','Burj Al Arab','Sheikh Zayed Grand Mosque, Abu Dhabi'],
'sri-lanka':['Nine Arch Bridge, Ella','Sigiriya rock fortress','Lighthouse on the south coast','Mirissa beach'],
'maldives':['Water villas from above','Island resort','Beach and lagoon','Jetty to the water villas'],
'thailand':['Wat Arun, Bangkok','Phi Phi islands','Royal pagoda gardens, Doi Inthanon','Wat Phra That Doi Suthep, Chiang Mai','Longtail boats','Wat Arun, Bangkok'],
'bali':['Ulun Danu Beratan temple','Nusa Penida','Tanah Lot at sunset','Rice terraces near Ubud'],
'vietnam':['Ha Long Bay','Hoi An at night','Ho Chi Minh City','Golden Bridge, Ba Na Hills','Rice terraces, Sapa','Lantern shop, Hoi An','Karst valley and pagoda'],
'singapore':['Marina Bay','Supertree Grove, Gardens by the Bay','The Merlion','Marina Bay at night'],
'philippines':['Island beach','El Nido, Palawan','Lagoon, Palawan','Kayangan Lake, Coron','El Nido, Palawan'],
'azerbaijan-georgia':['Gergeti Trinity Church, Kazbegi','Baku and the Flame Towers','Tbilisi old town','Flame Towers at dusk','Gergeti Trinity Church in summer'],
'mauritius-madagascar':['Le Morne Brabant, Mauritius','Baobabs, Madagascar','Le Morne from the air','Ring-tailed lemur','Le Morne beach'],
'bhutan':['Tiger’s Nest, Paro','Tashichho Dzong, Thimphu','A Bhutanese river valley'],
'rajasthan':['Hawa Mahal, Jaipur','Camel on the dunes, Jaisalmer','City Palace, Udaipur','Amber Fort, Jaipur','Camel ride at dusk','Mehrangarh Fort, Jodhpur','Lake Pichola, Udaipur'],
'leh-ladakh':['Pangong Lake','Thiksey Monastery','On the road in Ladakh','Thiksey from the air','Nubra valley','Stupas at Thiksey'],
'kashmir':['Houseboats on Dal Lake','Shikaras on Dal Lake','Gulmarg in winter','Shikara ride, Srinagar','Gulmarg'],
'sikkim':['Gurudongmar Lake','High lake in winter'],
'sikkim-darjeeling':['Sunrise on Kanchenjunga','Ropeway over the tea gardens, Darjeeling','Darjeeling ropeway'],
'north-east':['Waterfall in Meghalaya','Living root bridge, Meghalaya','Buddha statue, Tawang','Wei Sawdong Falls, Cherrapunji','Crossing a root bridge'],
'kerala':['Houseboat on the backwaters','Kovalam lighthouse','Tea estates, Munnar','Kerala backwaters'],
'temple-tour':['Temple gopuram, Tamil Nadu','Pamban Bridge, Rameshwaram','Fishing boat at Pamban','Pamban from the shore'],
'uttarakhand':['The Ganga at Rishikesh','Lake in the Kumaon hills','Kedarnath temple','Boats at Nainital','Tungnath temple in snow','Kedarnath'],
'karnataka':['Mysuru Palace','Stone chariot, Hampi','Mysuru Palace gardens','Fishing boat, Gokarna','Yana rocks','Vittala temple, Hampi'],
'pench':['Bengal tiger','Spotted deer'],
'kanha':['Sambar stag','Bengal tiger'],
'bandhavgarh':['Bengal tiger','Bengal tiger at rest'],
'ranthambore':['Bengal tiger','Tigers on a forest track'],
'kali-dandeli':['Black panther, Karnataka','White-water rafting','Grey hornbill'],
'bastar':['Chitrakote Falls'],
}
def caption(key):
    d,_,n=key.rpartition('-')
    if n.isdigit() and d in C: return C[d][int(n)-1]
    return C[key][0] if key in C else ''
def get(a):
    name,src=a; f=os.path.join(OUT,name+'.jpg')
    if os.path.exists(f): return
    src,_,pos=src.partition('@'); i=src[1:]
    u=(f'https://images.unsplash.com/photo-{i}?w=1920&q=82&fm=jpg&fit=max' if src[0]=='u' else
       f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w=1920')
    r=subprocess.run(['curl','-sf','-m','90','-o',f,u])
    if r.returncode: return print('failed',name,src)
    crop=[]
    if pos:
        w,h=map(int,subprocess.check_output(['identify','-format','%w %h',f]).split()); k=int(w*.72)
        crop=['-crop',f'{w}x{k}+0+{int((h-k)*float(pos))}','+repage']
    subprocess.run(['convert',f,'-auto-orient',*crop,'-resize','1800x2700>','-strip','-interlace','JPEG','-sampling-factor','4:2:0','-quality','78',f],check=True)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    jobs=[(d if n==0 else f'{d}-{n+1}',s) for d,l in S.items() for n,s in enumerate(l)]
    with ThreadPoolExecutor(8) as x: list(x.map(get,jobs))
    # light copies for tiles and galleries, remade whenever a photo is replaced
    os.makedirs(os.path.join(OUT,'small'),exist_ok=True)
    def small(n):
        a,b=os.path.join(OUT,n),os.path.join(OUT,'small',n)
        if not os.path.exists(b) or os.path.getmtime(b)<os.path.getmtime(a):
            subprocess.run(['convert',a,'-resize','860x1000>','-strip','-interlace','JPEG','-quality','74',b],check=True)
    with ThreadPoolExecutor(8) as x: list(x.map(small,[f for f in os.listdir(OUT) if f.endswith('.jpg')]))
    assert all(len(C[d])==len(S[d]) for d in S); print(len(jobs),'photos')
