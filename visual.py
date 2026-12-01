from io import BytesIO
from matplotlib.figure import Figure
from matplotlib.patches import Polygon

def _bytes(fig):
    b=BytesIO(); fig.savefig(b,format='png',dpi=150,bbox_inches='tight',facecolor='#f4f3ee'); return b.getvalue()

def painel():
    fig=Figure(figsize=(9,2.7),facecolor='#f4f3ee'); ax=fig.subplots(); ax.set_aspect('equal'); ax.axis('off')
    def face(points,c): ax.add_patch(Polygon(points,closed=True,facecolor=c,edgecolor='#806746',linewidth=.7))
    def cub(x,y,w,h,z):
        d=1.5; e=.65
        face([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],z)
        face([(x,y+h),(x+d,y+h+e),(x+w+d,y+h+e),(x+w,y+h)],'#e4c69c')
        face([(x+w,y),(x+w+d,y+e),(x+w+d,y+h+e),(x+w,y+h)],'#a9875e')
    cub(0,0,8,.15,'#c6a579')
    for x in [.2,2.7,5.2,7.5]: cub(x,.15,.3,1.05,'#b68b59')
    cub(0,1.65,8,.15,'#d7b68b')
    ax.text(10,2.15,'Contraplacado superior',color='#C65308',fontsize=10)
    ax.text(10,.9,'Vigas GL24h',color='#C65308',fontsize=10)
    ax.text(10,.1,'Contraplacado inferior',color='#C65308',fontsize=10)
    ax.set(xlim=(-.2,14),ylim=(-.25,2.7)); return _bytes(fig)

def apoio(j):
    fig=Figure(figsize=(7,1.25),facecolor='#f4f3ee'); ax=fig.subplots(); ax.axis('off'); ax.plot([0,8],[0,0],lw=5,color='#C65308')
    for x in ([0,8] if j!=2 else [0]):
        if j==0: ax.add_patch(Polygon([(x,0),(x-.25,-.4),(x+.25,-.4)],closed=True,color='#526779'))
        else: ax.plot([x,x],[-.5,.5],lw=5,color='#526779')
    for x in range(1,8): ax.annotate('',(x,.06),(x,.65),arrowprops={'arrowstyle':'->','color':'#E87916'})
    ax.set(xlim=(-.5,8.5),ylim=(-.55,.8)); return _bytes(fig)
