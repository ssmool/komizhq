from .common import *
def apply(ctx):
    y,x=coords(ctx)
    g=gray(ctx.rgb)
    # Apply halftone dots in shadows rather than across the entire photograph.
    shade=np.clip((.65-g)/.65,0,1)
    radius=1.9*np.sqrt(shade)
    dots=((x%7-3)**2+(y%7-3)**2)<=radius**2
    target=ctx.rgb*(1-.32*dots[...,None]*shade[...,None])
    return layer(target,uniform(ctx,.72))
