from .common import *
def apply(ctx):
    y,x=coords(ctx)
    paper=.025*np.sin(x*.8)*np.sin(y*.9)+.045*(noise(ctx)-.5)
    target=ctx.rgb*.84+.16+paper[...,None]-.045*edge(ctx)[...,None]
    return layer(target,uniform(ctx,.7))
