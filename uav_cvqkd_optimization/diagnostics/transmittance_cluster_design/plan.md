# Phase1 transmittance range and cluster design

Spec: author_request.txt. Stop after range/distribution/quality/boundary design. No grouped rates, effectiveexcessnoise, nativeQKD/Holevo, finite-sizeyield oroptimizer calls.

Evidence: historical0.30m fixedsource/xi_ch.0136det.005, nottarget0.55. Highestmatched data are priorcumulativeper-slotCSV/NPZstoredmoments andcloudloss, notmeasurements. Otheropticalsampleshavemismatchedhardware; no calibratedopticaltemporalprocess. Retainedlaw M0defect preserved, notnormalized/resampled. Keep1000originalcoarseintervals0..999s,notquasi-staticmeasurementpackages. Cloudtau300s/advection40/5=8s are NOTopticalcoherence.

Primarydesigntag: existing per-slot T_eff_conditional (effectiveproxy, noteta_i orT_hat). Also reportconditionalmeaneta andcloudtau distinctly. Static51x51clearinventory hasnodes,notpackages/signals. ReusebaseA/B/C0.1dB only, notpreviousfiniteyield/bestJoutputs; all Cphysicalproxyrecords retainedforanalysiswithaccepted/rejectedseparate. No low-tail trimming,unknowninstantaneouszeros acknowledged(statisticalAoAzeroatomexists),operativeerasuresnotphysicalzeros.

Signalcounts inheritedexplicitillustrativefs1e5PE.2:100k emitted/20kPE/80keligible peracceptedinterval. Unweighted,emitted-weighted andeligible-weightedstatistics clearlydistinguished;zeroeligibleweightsconditionondatasetandneverhideoriginalphysicaltail. Sparse<10coarserecords isdescriptiveonly.

J1/2/3/5/10/20 equalwidthandtie-preservingweightedempiricalquantiles. Radial3globalzones0..sqrt(2)*1000m useactualq,nottransmittancebins;outerzonepotentiallyunvisited. Allboundaries/counts/weights exported, finalrightendincluded. Quality usesstoredmoment-impliedVar(sqrteta) plusbetweenslotcomponent, notVar(sqrtmeaneta)asfullfading; noexportgroupTf/xi/key. Measurementuncertainty/distinguishabilityunavailable.

Preferredinitialscheme chosenfromdistribution/occupancy/uncertaintyonly,neverpreviouskeyyield. Ifmeasurement-data insufficient, recommendJ1asbaselineandmarkmulti-Jschemesprovisional. PrintpreciseJ3boundariesforstaticandper-pathC_all/Caccepted,withJ5fineralternative. No finite-sizeoptimumclaim.

Files: run.py,plots.py,test_design.py,config.json andrequestedCSVs/recommendation/figures/report/manifests/verificationinthisnewdirectory. Protectalloldartifacts. ReusepureLinkGeometry andexistingequalwidthhelper;do notimportpreviousNative/finite_key.

Tasks:
- [x] TDDstats/weightedquantiles/ties/zeros/constantbins/signalconservation/momentquality/sourcefidelity/scopeguard.
- [x] Implementoffline packageinventory/stats/distributions/EW-EF-radialcomparisons/boundaries,runactualdata.
- [x] FivePNG/PDFfigures,independentreview,sourceprotection,focusedtests,Vietreport/verification. No commit/push.
