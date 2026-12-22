"""Three sampling frames from the version 1.4 Reef features in the GBRMPA/IMAS polygon layer."""
from pathlib import Path
import shapefile,shapely as sh,zipfile
import numpy as np,collections,csv
from shapely.geometry import shape
url='https://geoserver.imas.utas.edu.au/geoserver/seamap/wfs?version=1.0.0&request=GetFeature&typeName=SeamapAus_QLD_GBR_features&outputFormat=SHAPE-ZIP'
def make(path='GBR.zip'):
    src=shapefile.Reader(path)
    n=0; records=[]; feats=[]; named=[]; xy=[]; bad=0
    for ix,r in enumerate(src.iterRecords()):
        if r.FEAT_NAME!='Reef':continue
        g=shape(src.shape(ix).__geo_interface__)
        if not g.is_valid:
            bad+=1;g=sh.make_valid(g)
        assert g.is_valid
        x,y=r.X_COORD,r.Y_COORD
        feats.append(g);xy.append((x,y))
        row=round((-10.275-y)*20)
        col=round((x-141.925)*20)
        assert 0<=row<290 and 0<=col<227
        records.append((r.GBR_ID,r.GBR_NAME,x,y,row,col,int(g.covers(sh.Point(x,y)))))
    assert len(records)==len(set(r[0] for r in records))==3862
    print('features, point inside, invalid geometry',len(feats),sum(r[-1] for r in records),bad)
    print('envelope',sh.total_bounds(feats))
    inside=collections.Counter((r[4],r[5])for r in records if r[-1])
    weights=collections.Counter((r[4],r[5])for r in records)
    yc=-10.275-.05*np.arange(290)
    xc=141.925+.05*np.arange(227)
    y,x=np.meshgrid(yc,xc,indexing='ij')
    pts=sh.points(x.ravel(),y.ravel())
    sq=sh.box(x.ravel()-.025,y.ravel()-.025,x.ravel()+.025,y.ravel()+.025)
    tree=sh.STRtree(feats)
    i,j=tree.query(sq,predicate='intersects')
    touched=np.unique(i)
    center=np.unique(tree.query(pts,predicate='intersects')[0])
    def cells(idx):return set(divmod(int(v),227)for v in idx)
    overlap=cells(touched);contained=cells(center)
    assert contained<=overlap
    print('cells',len(weights),'on reef',len(set(weights)&overlap),'intersect',len(overlap),'center inside',len(contained))
    print('ties',sum(abs(x*20-round(x*20))<1e-8 or abs(y*20-round(y*20))<1e-8 for x,y in xy))
    union=set(weights)|overlap
    with open('frame.csv','w',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('key row col lat lon refs inside_refs polygon center'.split())
        for a,b in sorted(union):
            w.writerow([a*227+b,a,b,round(yc[a],3),round(xc[b],3),weights[a,b],inside[a,b],int((a,b)in overlap),int((a,b)in contained)])
    with open('features.csv','w',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('feature label lon lat row col in_geometry'.split());w.writerows(sorted(records))
if __name__=='__main__':make()
