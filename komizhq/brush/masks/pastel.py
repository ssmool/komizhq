from .common import *
def apply(ctx):
    y,x=coords(ctx)
    texture=(noise(ctx)-.5)*.14 + .035*np.sin(y*1.8+x*.9)
    return layer(ctx.rgb*.85+.13+texture[...,None],uniform(ctx,.8))
