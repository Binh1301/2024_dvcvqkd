# Dynamic-cloud channel clustering diagnostic — execution plan

User task: author_request.txt. This is an independent illustrative historical0.30m diagnostic, not target0.55m, originaloptimizer output, calibrated HAP-UAV ray trace or composable security.

## Design and predeclared assumptions

- Preserve current/historical models and results; newdirectoryonly. Reuse1000savedframes t0..999s,dt1s,grid50x50centers20+40i,seed20261111; no cloud generation.
- Reuse exacthistoricalPhase5E0.30m fixedMBsource,VA1.358333319784304,nu_raw.3,xi_ch.0136,xi_det.005,beta.95. Native pureEq14/homodyne kernels already exposed bysrc.eq14_cloud_diagnostic.primitives(); nevercall its .0186hardcoded evaluate() and never substitute currentheterodyne model. Initialload_sources() stopped correctly on sourcehash drift. Recover ONLYexactfixedsourcebytes fromGit byoriginalSHA; authenticatePMF/amplitude hashes/C/w/VA and preserveINSUFFICIENT_EVIDENCE. No guards disabled or sourcefilesmodified. A preliminary3pointclear check reproducedstoredrawSKR bit-for-bit; formalpreflight reruns and recordsit beforenewgroups.
- No matchedoptimizer trajectories are available. Use3explicitdeterministic analyticpaths withsameq0(1000,1000): stationary; horizontalx=1000+800sin(2pi*t/1000),y1000; circlex=1000+400sin(...),y=1400−400cos(...). Positions arecontinuous, maxspeed~5.03m/s. Not energy-optimized/missionvalidated. Queryclear moments atnearestnative40mnode (maxerror28.3m) andcloudcell byhalf-openfloor(q/40),boundary2000→49. Recordtrueq andqueriedlocations; no interpolationasinstantaneousT.
- Saved cloudloss is verticalreferencecolumn/zenith0,not3DLOS. Treat it ONLYasexternalsynthetic scalar loss at1550nm withbaselineconditionalfadinglawunchanged. Explicitconditionalindependence/passive-lossassumption,missingcloudlayergeometry/calibration. Source0.55operationalthreshold unvalidated. No claim ofexactphysicalgeometrymatch.
- Sample framek atleftboundaryt=k,collectioninterval[k,k+1);missiondurationKseconds,notlasttimestampK−1. Per-slot tags=conditionalmeaneta,notinstantaneouseta or measuredCSIpackages.
- ScenariosAallretained/no attenuation;Bstoredillustrative0.1dBbinarymask andclear moments;Cphysicaltau=10^(−A/10)withsameoperational0.1dBcutoff. Ccutoffs0.5,1.0,None arepredeclaredsensitivities,notcalibratedQKDthresholds. Rejectslots fromeligible dataset;keepphysicalpositiveτ/momentsandneverreplacewithzeroηsamples.
- Conditionalm1=tau*m1clear,mh=sqrt(tau)*mhclear,M0retained. Groupmomentsweightedbyeligiblekeys. Nout=Var(sqrteta)*VA+.0136*meaneta+.005*meanM0; detector term NOTtau-scaled. Preserveinherited~1e−10massdefect; no renormalization/GMproofclaim.
- Analystillustrativesignalsettings:fs1e5uses/s,PEfraction.2,epsilon3e−8. These are explicitdiagnostic assumptions,not recoveredmissiondefaults. Emitted,operationalrejected,PEdisclosed,eligiblekeysignals trackedseparately. Primaryproxybudgetε_j=(n_j/n_total)*ε; secondaryequal allocationamongnonemptyclusters. Emptyclusterskey0andε0. Epsilonallocationisproxybookkeeping,notDMsecurityproof.
- J1,2,3,5,10,20,30,50;equalwidthandtie-preservingquantilebins onretainedslotmeaneta. Reusepreviousbinninghelper. Allslotweightsuniformwithinsetting,sofrequency=signalfrequency. GroupSKRcomputedfreshwithfixedsource/unmodifiedkernels;noVA/nuoptimization. Existingfinite_key usedunchanged percluster. No average-slot-SKR shortcut forpooledstates.
- One-factor sensitivities:fs1e4/1e5/1e6,PE.1/.2/.5,K250/500/1000,proportional/equal_nonemptyε. Cachedgroupkernels reusable acrossuniformsignalrates; no fullfactorialexpansion.

## Literature binding

Hosseinidehaj arXiv2002.03476 PDFEq20/21:signal-weightedconditionalmoments,noisevariance. ItsGMheterodyne/trusteddetectorproof differsfromnativehomodyneMB/untrustednoise. Eq1/2 structurallength has PEconfidenceHolevo,AEPandhashterms; these unavailableDMquantities areNOTreplacedwiththe7sqrt(nlog)proxy. Ruppert arXiv2011.04386 discussesrealshortpackageestimation/estimatorbias;our1sslots useoracleconditionalmoments,notmeasuredCSI.

## Tasks
- [x] TDD:13newcases,including weightedmoments/noise/emptygroups/accounting/sourceauth; rendererlabel/cache-onlyguards reproducedRED→GREEN.
- [x] Config/inputseals/exactfixed-sourcepreflight,per-slotmoments andnativegrouped rates implemented. ClearI/chi/K residuals0at3referencegeometries.
- [x] Actual2304configurations computedwith2064unique nativekernel evaluations,0nativefailures. Allsignal/epsilon/sumidentitiesverified;baselineC0.1dBhasnogain,broaderC sensitivitieshaveconditionalgains.
- [x] Six600dpiPNG/vectorPDFpairs,allsettings24997clusterrows,K-specific422448assignments,18000slotrows,CSV/NPZ,seals,Vietnameseanswers andindependentreviewcomplete. Combinedscoped24testsPASS3.84s(13new+11regressions),450protectedfilesunchanged. No commit/push.

Execution dispositions: initialnumericalstagecompletedbeforeMathTextlabelrenderfailure. Archivedinitialsourcesandcachednativevaluespreserved. Cache-onlyresumeexportsnewoutput/complete;fourpriornumericalCSVsexactbyte-identical,0freshkernels. Fixedallsettings/horizonauditgap withregressiontest. Finalvisualrevisiononlymakeskeyaxesnonnegativeandlabelsall-zero panel;renderrevisionmanifestrecordsproducerhashes. Initialnativewalltimewasnotrecorded,notinferredfrom17.05scache-onlyexport.

No paper recommendation: resultsdependonuncalibratedcutoff,coarseoracleconditional-tags/nearestqueries,illustrativecounts/PE,epsilonproxyallocation,fixedsource/retained-law evidence andunvalidatedDMsecuritymapping. Target0.55m andfrozenmodel/publication gatesremainunchanged.
