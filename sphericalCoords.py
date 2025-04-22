import numpy as np
import lashlist as ll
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
    tipping_point = np.array([CGx,CGy,0])
    #position = position-[CGx,0,0]
    load_moment = np.array([0,0,0])
    y = load.longitudinalSliding
    x = load.transverseSliding
    print('x,y',x,y)
    yFr = np.cross([CGx,CGy,CGz]-tipping_point,[0,load.mass*9.81*load.fcofl*np.cos(np.deg2rad(load.slope)),0])
    xFr = np.cross([CGx,CGy,CGz]-tipping_point,[load.mass*9.81*load.fcofl*np.cos(np.deg2rad(load.slope)),0,0])
    load_moment = np.cross(position-tipping_point,[x,y,0]) 
    load_moment = abs(load_moment)
    cg_moment = np.cross([CGx,CGy,CGz]-tipping_point,[0,0,-1*load.mass*9.81])
    idealLash = ll.lashD['lashes']
    moment_matrix_initial = np.array(xFr+yFr)+cg_moment
    moment_matrix_initial = abs(moment_matrix_initial)

    for _ in idealLash:
        moment_matrix = np.cross(_.LoadPosition-tipping_point,_.LashingForceForMoments)
        moment_matrix_initial=moment_matrix_initial+abs(moment_matrix)
    
    if len(lashings) == 0:
        print('No lashing specified')

    elif sum(s**2) > sum(load_moment**2):
        #print('No tipping')
        pass
    else:
        #print('Tipping Occurs')    
        pass
    print('Total moment applied Mx:{} ,My:{},Mz:{}'.format(moment_matrix_initial[0],moment_matrix_initial[1],moment_matrix_initial[2]))
    print('Total moment generated  Mx:{} ,My:{},Mz:{}'.format(load_moment[0],load_moment[1],load_moment[2]))




def optimizecoordinates(lashing,load):
    pass
    


