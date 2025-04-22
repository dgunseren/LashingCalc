import forces as ff
import numpy as np
import lashlist as ll
class LashGod:
    def __init__(self):
        self.F =0
        self.A = 0
        self.R = 0
        self.L = 0



def transverseSliding(load,lashings,forces):
    lg = LashGod()
    lg.R = 0
    lg.L = 0
    requiredLashing = 0

    xForces = forces.xyDict['totalX']
    totalLashingX = 0
    friction = lashings[0].FrictionCoefficient * load.weight
    load.transverseSliding = xForces

    for _ in lashings:
        totalLashingX = totalLashingX+ abs(_.fx)
    finalforceX = totalLashingX+friction*np.cos(np.deg2rad(forces.slope))


    if xForces<finalforceX:
        print('No transverse sliding occurs.')
    else:
        print('Transverse sliding!! Check lashing!')
        flag = 1
        
        while flag:
            finalforceX = finalforceX+ lashings[0].fx
            requiredLashing = requiredLashing+1
            if xForces<finalforceX:
                print('You need %d more lashing on right and left side' % requiredLashing)
                ff.Forces.required_lashings['R'] = requiredLashing
                ff.Forces.required_lashings['L'] = requiredLashing
                flag = 0
                requiredLashing = 0
    ll.resultantForces['LashingForceTransverse'] = finalforceX
    ll.resultantForces['Transverse'] = xForces
    ll.resultantForces['SafeTransverse'] = finalforceX/xForces
    print('Transverse Safety Factor:',ll.resultantForces['SafeTransverse'])
    

    #longtidunalSlidingTest(load,lashings,forces,lg)




        

    


def longtidunalSliding(load,lashings,forces):
    longtidunalSlidingTest(load,lashings,forces)
    '''
    coef = forces.xyDict['coefFront']/forces.xyDict['coefBack']

    yForces = forces.xyDict['totalY']
    totalLashingY = 0
    friction = lashings[0].FrictionCoefficient * load.weight
    load.longitudinalSliding = yForces

    for _ in lashings:
        totalLashingY = totalLashingY+ abs(_.fy)
    finalforceY = totalLashingY+friction*np.cos(np.deg2rad(forces.slope))

    if yForces<finalforceY:
        print('No longtidunal sliding occurs.')
    else:
        print('Longtidunal sliding occurs.')
        flag = 1
        requiredLashing = 0
        while flag:
            finalforceY = finalforceY+ lashings[0].fy
            requiredLashing = requiredLashing+1
            if yForces<finalforceY:
                if coef>1 or coef == 1:
                    print('You need %d more lashing on front' % max(requiredLashing,requiredLashing*coef))
                    print('You need %d more lashing on back' % min(requiredLashing,requiredLashing*coef))
                if coef<1:
                    print('You need %d more lashing on front' % min(requiredLashing,requiredLashing*coef))
                    print('You need %d more lashing on back' % max(requiredLashing,requiredLashing*coef))

                flag = 0
                '''

    
def longtidunalSlidingTest(load,lashings,forces,lashGod = None):

    friction = lashings[0].FrictionCoefficient * load.weight
    AftLashingMustWithStand = forces.xyDict['totalplusY']
    FrontLashingMustWithStand = forces.xyDict['totalminusY']

    totalLashingFYPlus =  load.weight*lashings[0].FrictionCoefficient*np.cos(np.deg2rad(forces.slope))
    totalLashingFYMinus = load.weight*lashings[0].FrictionCoefficient*np.cos(np.deg2rad(forces.slope))
    numberOflashingsAft = 0
    numberOflashingsFront = 0
    load.longitudinalSliding = forces.xyDict['totalplusY']

    for _ in lashings:
        if _.RelativeSide == 'F':
            totalLashingFYMinus = totalLashingFYMinus+ abs(_.fy)
    for _ in lashings:
        if _.RelativeSide == 'A':
            totalLashingFYPlus = totalLashingFYPlus+ abs(_.fy)

    if AftLashingMustWithStand<totalLashingFYPlus:
        print('No Sliding towards front')
    else:
        print('Sliding towards front')
        flag =1
        while flag:
            numberOflashingsAft = numberOflashingsAft+1
            totalLashingFYPlus = totalLashingFYPlus+ lashings[0].fy
            if AftLashingMustWithStand<totalLashingFYPlus:
                print('You need %d more lashings on aft' % numberOflashingsAft)
                ff.Forces.required_lashings['A'] = numberOflashingsAft
                flag = 0
                requiredLashing = 0


    if FrontLashingMustWithStand<totalLashingFYMinus:
        print('No Sliding towards back')
    else:
        print('Sliding towards back')
        flag =1
        while flag:
            numberOflashingsFront = numberOflashingsFront+1
            totalLashingFYMinus = totalLashingFYMinus+ lashings[0].fy
            if FrontLashingMustWithStand<totalLashingFYMinus:
                print('You need %d more lashings on front' % numberOflashingsFront)
                ff.Forces.required_lashings['F'] = numberOflashingsFront
                flag = 0
                requiredLashing = 0
    ll.resultantForces['Longitudinal'] = max(AftLashingMustWithStand,FrontLashingMustWithStand)
    ll.resultantForces['LashingForceLongitudinal'] = max(totalLashingFYMinus,totalLashingFYPlus)
    ll.resultantForces['SafeLongitudinal'] = max(totalLashingFYMinus,totalLashingFYPlus)/max(AftLashingMustWithStand,FrontLashingMustWithStand)
    print('Longtitudunal Safety Factor:',ll.resultantForces['SafeLongitudinal'])


def optimizeCoordinates(lashing):
    pass















