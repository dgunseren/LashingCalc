import numpy as np

def convertForceToSpherical(lashing):

    if lashing.RelativeSide == 'R':
        if lashing.leaningtoward == 'R':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = 90 - lashing.beta
        if lashing.leaningtoward == 'L':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = 270+ lashing.beta

    elif lashing.RelativeSide == 'L':
        if lashing.leaningtoward == 'R':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = 270 - lashing.beta
        if lashing.leaningtoward == 'L':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = 90 + lashing.beta

    elif lashing.RelativeSide == 'F':
        if lashing.leaningtoward == 'R':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = 180 - lashing.beta
        if lashing.leaningtoward == 'L':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = lashing.beta
    elif lashing.RelativeSide == 'A':
        if lashing.leaningtoward == 'R':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = 360 - lashing.beta
        if lashing.leaningtoward == 'L':

            sphericalAlpha = lashing.alpha + 90
            sphericalBeta = 180+ lashing.beta

    [Fx,Fy,Fz] = [np.cos(np.deg2rad(sphericalBeta))*np.sin(np.deg2rad(sphericalAlpha))*lashing.BreakingStrength*9.81,
                np.sin(np.deg2rad(sphericalAlpha))*np.sin(np.deg2rad(sphericalBeta))*lashing.BreakingStrength*9.81,
                lashing.BreakingStrength*np.sin(np.deg2rad(sphericalAlpha))*9.81]
    lashing.LashingForceForMoments = np.array([Fx,Fy,Fz])    


def checktipping(load, lashings):
    CGx = load.cgx/2
    CGy = -1*load.cgy/2
    CGz = load.cgz/2
    s = np.array([0,0,0])
    moment_matrix = np.array([0,0,0])
    position = np.array([CGx,CGy,CGz])
    load_moment = np.array([0,0,0])
    y = load.longitudinalSliding-load.mass*9.81*load.fcofl*np.cos(np.deg2rad(load.slope))
    x = load.transverseSliding-load.mass*9.81*load.fcofl*np.cos(np.deg2rad(load.slope))
    load_moment = np.cross([x,y,0],position)



    for _ in lashings:
        moment_matrix = np.cross(_.LoadPosition,_.LashingForceForMoments)
        s=s+moment_matrix

    if sum(s**2) > sum(load_moment**2):
        print('No tipping')
    else:
        print('Tipping Occurs')    

def optimizeCoordinates(lashing,load):
    pass
    


