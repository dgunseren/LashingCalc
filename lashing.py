import numpy as np

class Lashing:
    lashDict = {
        'frictionCoefficient':0,
        'breakingStrength':0,
    }
    def __init__(self,alpha,beta,BreakingStrength,FrictionCoefficient,RelativeSide,groundPosition=[0,0,0],LoadPosition=[0,0,0] ):
        self.alpha = alpha
        self.beta = beta
        self.BreakingStrength = BreakingStrength
        self.FrictionCoefficient = FrictionCoefficient
        self.RelativeSide = RelativeSide
        self.groundPosition = groundPosition
        self.LoadPosition = LoadPosition
        self.ConversionFx = 0
        self.ConversionFy = 0
        self.ConversionFz = 0
        self.leaningtoward = 'R'
        self.LashingForceForMoments=[0,0,0]
        self.transverseSliding = 0
        self.longitudinalSliding = 0
        self.forces()
        self.effectiveCoeff()
        

    def forces(self):
        self.fxCoef = (np.cos(np.deg2rad(self.alpha)*np.cos(np.deg2rad(self.beta))+self.FrictionCoefficient*np.sin(np.deg2rad(self.alpha))))
        self.fyCoef = (np.cos(np.deg2rad(self.alpha)*np.sin(np.deg2rad(self.beta))+self.FrictionCoefficient*np.sin(np.deg2rad(self.alpha))))
    def effectiveCoeff(self):
        self.fx = self.fxCoef*self.BreakingStrength*9.81
        self.fy = self.fyCoef*self.BreakingStrength*9.81