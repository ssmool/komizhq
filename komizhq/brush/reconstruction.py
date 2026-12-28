"""KABA v2: multiscale abstraction, chromatic regions, and pigment reconstruction.

Analysis still uses the original RGB (20px windows). Region growth and
reconstruction use a smoothed CIELAB guide while preserving major boundaries.
The final stage starts from reconstructed colors, never a photographic overlay.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
from .color import weighted_color_mode, rgb_to_lab, delta_e
from .regions import centers, bounds, grow_color_region, boundary_bands, overlap_weights

def _mean(a,r,valid):
    size=(2*r+1,2*r+1,1)
    if valid.all():
        return ndi.uniform_filter(a,size=size,mode="reflect")
    weights=valid[...,None].astype(np.float32)
    numerator=ndi.uniform_filter(a*weights,size=size,mode="reflect")
    den=ndi.uniform_filter(weights,size=size,mode="reflect")
    return np.divide(numerator,den,out=np.zeros_like(numerator),where=den>1e-7)

def guided_self(a,r,eps,valid):
    """Per-channel Lab guided filter; local mean normalized by alpha."""
    if r<1:
        return a.copy()
    m=_mean(a,r,valid)
    var=np.maximum(_mean(a*a,r,valid)-m*m,0)
    coeff=var/(var+np.asarray(eps,np.float32))
    bias=m-coeff*m
    out=_mean(coeff,r,valid)*a+_mean(bias,r,valid)
    out[~valid]=a[~valid]
    return out.astype(np.float32)

def simplify(lab,valid,config):
    # Three scales: detail, color masses, detail.
    r=config.adaptive_range
    power=config.abstraction/100
    if power==0:
        return lab.copy()
    a=guided_self(lab,max(1,round(.055*r)),[18+52*power,22+63*power,22+63*power],valid)
    a=guided_self(a,max(1,round(.12*r)),[18+52*power,22+63*power,22+63*power],valid)
    a=guided_self(a,max(1,round(.055*r)),[12+16*power,14+20*power,14+20*power],valid)
    return (lab*(1-power)+a*power).astype(np.float32)

def _gradient(x,axis):
    if x.shape[axis]<2:
        return np.zeros_like(x)
    return np.gradient(x,axis=axis).astype(np.float32)

def _smooth_valid(a,valid,sigma):
    weight=valid.astype(np.float32)
    den=ndi.gaussian_filter(weight,sigma)
    if a.ndim==3:
        num=ndi.gaussian_filter(a*weight[...,None],(sigma,sigma,0))
        return np.divide(num,den[...,None],out=np.zeros_like(num),where=den[...,None]>1e-6)
    num=ndi.gaussian_filter(a*weight,sigma)
    return np.divide(num,den,out=np.zeros_like(num),where=den>1e-6)

def edge_field(lab,valid,sharpness=60):
    """Scale-controlled photographic outlines with fine detail suppressed."""
    blur=2.35-.012*sharpness
    sm=_smooth_valid(lab,valid,blur)
    dx=_gradient(sm,1);dy=_gradient(sm,0)
    magnitude=np.sqrt(np.sum(dx*dx+dy*dy,axis=-1))
    # Strong boundaries, not noise patterns or photographic grain.
    edge=np.clip((magnitude-(2.8-.009*sharpness))/7.0,0,1)**.82
    edge=ndi.maximum_filter(edge,3)
    edge=ndi.gaussian_filter(edge,.6)
    return (edge*valid).astype(np.float32)

def directional_grain(light,seed,valid=None):
    """Anisotropic stochastic microtexture guided by the structure tensor."""
    h,w=light.shape
    if valid is None:
        valid=np.ones((h,w),bool)
    L=_smooth_valid(light,valid,1.6)
    dx=_gradient(L,1);dy=_gradient(L,0)
    xx=ndi.gaussian_filter(dx*dx,3.0)
    yy=ndi.gaussian_filter(dy*dy,3.0)
    xy=ndi.gaussian_filter(dx*dy,3.0)
    angle=.5*np.arctan2(2*xy,xx-yy)+np.pi/2
    coherence=np.sqrt((xx-yy)**2+4*xy*xy)/(xx+yy+1e-5)
    # In flat areas, use smooth, varying orientation without regular stripes.
    rng=np.random.default_rng(seed)
    random_angle=ndi.gaussian_filter(rng.standard_normal((h,w),dtype=np.float32),max(2,min(h,w)/40))
    scale=max(float(random_angle.std()),1e-5)
    angle=np.where(coherence>.25,angle,random_angle/scale)
    ux=np.cos(angle);uy=np.sin(angle)
    noise=rng.standard_normal((h,w),dtype=np.float32)
    noise=ndi.gaussian_filter(noise,.75)
    Y,X=np.mgrid[:h,:w].astype(np.float32)
    tex=np.zeros((h,w),np.float32)
    for t in (-4,-2,0,2,4):
        tex+=ndi.map_coordinates(noise,[Y+t*uy,X+t*ux],order=1,mode="reflect",prefilter=False)
    tex/=5
    tex/=max(float(tex.std()),1e-5)
    return np.clip(tex,-2.5,2.5)*valid

def palette_reconstruct(lab,valid,n,seed,amount):
    """Palette learned from the image itself; no generative model is used."""
    if amount<=0 or not valid.any():
        return lab.copy(),0
    flat=lab[valid]
    rng=np.random.default_rng(seed)
    select=rng.choice(len(flat),min(len(flat),24000),replace=False)
    sample=flat[select]
    unique=np.unique(np.round(sample,decimals=2),axis=0)
    if len(unique)<=n:
        # For uniform regions, retain actual colors without quantization noise.
        if len(unique)==1:
            return lab.copy(),1
        cent=unique.astype(np.float32)
    else:
        cent,_=kmeans2(sample,n,iter=18,minit="++",seed=rng,missing="warn")
        cent=cent[np.isfinite(cent).all(axis=1)]
    if len(cent)==0:
        return lab.copy(),0
    # A k-d tree finds the nearest color without a matrix of millions of distances.
    tree=cKDTree(cent)
    out=lab.copy()
    _,idx=tree.query(flat,k=1)
    out[valid]=flat*(1-amount)+cent[idx]*amount
    return out.astype(np.float32),len(cent)

def reconstruct_regions(rgb,lab,valid,config):
    guide=simplify(lab,valid,config)
    total=np.zeros_like(guide)
    weights=np.zeros(guide.shape[:2],np.float32)
    covered=np.zeros(guide.shape[:2],bool)
    shadowfield=np.zeros(guide.shape[:2],np.float32)
    lightfield=np.zeros(guide.shape[:2],np.float32)
    h,w=valid.shape
    count=0
    oil=config.brush_oiliness/100
    strength=config.abstraction/100
    for cy in centers(h,config.stride):
        ty=bounds(cy,config.base_range,h)
        for cx in centers(w,config.stride):
            tx=bounds(cx,config.base_range,w)
            # The dominant color is selected from the original photo and belongs to the central block.
            p=weighted_color_mode(lab[ty,tx],rgb[ty,tx],valid[ty,tx])
            if p is None:
                continue
            sy=ty.start+p.y; sx=tx.start+p.x
            ry=bounds(sy,config.adaptive_range,h);rx=bounds(sx,config.adaptive_range,w)
            ly=sy-ry.start;lx=sx-rx.start
            area=guide[ry,rx]
            vm=valid[ry,rx]
            # The guide center is robust to noise; the original color influences the pigment.
            anchor=guide[sy,sx]
            region,distance=grow_color_region(area,vm,anchor,ly,lx,config.color_tolerance)
            if not region.any():
                continue
            inner,outer=boundary_bands(region,vm,config.sharpness)
            pigment=anchor*.82+p.lab*.18
            flatten=(.48+.47*strength)*(.85+.15*oil)
            target=area+(pigment-area)*flatten
            # Outer highlights respect neighboring colors without painting the pigment over them.
            halo=outer*np.clip(1-(distance-config.color_tolerance)/max(config.color_tolerance*.7,1),0,1)
            weight=overlap_weights(region.shape,ly,lx)*region
            total[ry,rx]+=target*weight[...,None]
            weights[ry,rx]+=weight
            shadowfield[ry,rx]=np.maximum(shadowfield[ry,rx],inner)
            lightfield[ry,rx]=np.maximum(lightfield[ry,rx],halo)
            covered[ry,rx]|=region
            count+=1
    # Unseeded regions receive the reconstructed guide, never the raw photograph.
    mapped=guide.copy()
    take=weights>1e-5
    region_image=guide.copy()
    region_image[take]=total[take]/weights[take,None]
    # Composition preserves structural gradients for the face and guitar.
    region_mix=.48+.12*oil
    mapped=(guide*(1-region_mix)+region_image*region_mix).astype(np.float32)
    mapped,_=palette_reconstruct(mapped,valid,config.palette_size,config.seed,
                                 config.abstraction/100*.92)
    # Local boundaries darken substantially only when supported by a structural gradient.
    edges=edge_field(lab,valid,config.sharpness)
    shadow=shadowfield*edges*(config.shadows/100)*7
    highlight=lightfield*(1-edges)*2.5
    mapped[...,0]+=highlight-shadow
    mapped[...,0]+=(config.brightness-50)*.48
    # Separate the outline from texture; black intensity is proportional to local light.
    ink=edges*(config.contour_strength/100)*(.78+.20*config.shadows/100)
    mapped[...,0]*=1-ink
    mapped[...,1:]*=(1-.44*ink[...,None])
    if oil:
        texture=directional_grain(mapped[...,0],config.seed,valid)
        mapped[...,0]+=texture*oil*1.8
    mapped[...,0]=np.clip(mapped[...,0],0,100)
    return mapped,count,covered,edges
