from sklearn.ensemble import RandomForestClassifier
X=[]; y=[]
for m in range(1,13):
 for wd in range(7):
  for h in (6,10,14,18,20,22):
   for price in (500,800,1200,1600):
    for days in (1,3,7,15,30):
     score=(1.5 if wd>=4 else 0)+(1.2 if h>=18 else 0)+(0.8 if m in (4,5,6,10,11,12) else 0)+(1 if days<=3 else 0)+(0.8 if price<=900 else -0.4)
     X.append([m,wd,h,price,4.2,days]); y.append(2 if score>=3.2 else 1 if score>=1.8 else 0)
model=RandomForestClassifier(n_estimators=100,random_state=42,max_depth=8).fit(X,y)
def predict_demand(month,weekday,departure_hour,price,rating,days_before):
 if not 1<=month<=12 or not 0<=weekday<=6 or not 0<=departure_hour<=23 or price<=0 or not 1<=rating<=5 or days_before<0: raise ValueError("Input values are outside valid ranges.")
 p=model.predict_proba([[month,weekday,departure_hour,price,rating,days_before]])[0]; pred=int(model.predict([[month,weekday,departure_hour,price,rating,days_before]])[0]); labels={0:"LOW",1:"MEDIUM",2:"HIGH"}
 return {"demand":labels[pred],"confidence":round(max(p)*100,2),"probabilities":{"LOW":round(p[0]*100,2),"MEDIUM":round(p[1]*100,2),"HIGH":round(p[2]*100,2)}}
