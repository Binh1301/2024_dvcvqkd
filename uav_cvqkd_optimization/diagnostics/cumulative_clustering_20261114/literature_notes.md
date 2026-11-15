# Primary-source literature binding

1. Ruppert et al., *Fading channel estimation for free-space continuous-variable secure quantum communication*, [arXiv2011.04386](https://arxiv.org/pdf/2011.04386). ArXiv posted2020; journal New Journal of Physics21,123036(2019), [DOI](https://doi.org/10.1088/1367-2630/ab5dd3). Eq11–12 use effective T equal to squared mean square-rootT, and output noise including variance(sqrtT) times modulation-dependent variance. It uses Gaussian/homodyne processing and short measurement packages with randomly revealed signals. Estimated-transmittance clustering can bias conditional parameter estimates (Sec3.3); oracle simulation tags do not validate that estimator.

2. Hosseinidehaj et al., *Composable finite-size effects in free-space CV-QKD systems*, [arXiv2002.03476 PDF](https://arxiv.org/pdf/2002.03476), journal Physical Review A103,012605(2021). PDFEq20–21 define cluster-conditioned amplitude/moment averages and fading noise. They use normalized conditional distributions, not native-node counts as pulse counts. The protocol is Gaussian modulation/heterodyne; AppendixA assumes detector noise inaccessible to Eve (trusted). Those security assumptions differ from this historical homodyne/untrusted-noise MB diagnostic.

PDFEq20–21, in our symbols:

```text
T_f,j = <sqrt(eta)>_j²
T_f,j xi_f,j = [<eta>_j - <sqrt(eta)>_j²] (V-1) + <eta xi_eta>_j
```

The structural key-length expression in their PDFEq1–2 is

```text
ell_j = n_j [beta I_j - chi_j^(epsilon_PE,j)]
        - sqrt(n_j) Delta_AEP,j - 2 log2(1/(2 bar_epsilon_j)).
```

Their cluster analysis allocates component failure budgets proportionally to cluster probability P_j and uses corresponding parameter-estimation samples. AEP depends on the cluster block size, smoothing/security parameters and Bob's digitization precision d; d is not automatically log2(256). Their total failure budget includes smoothing, hashing, PE and correctness terms. We have not transferred this proof to256-state MB-QAM, inferred PE confidence bounds from oracle moments, or equated our scalar proxy epsilon with all their components.

This experiment borrows signal-weighted moment aggregation and clustering structure only. Primary epsilon_j=P_j epsilon_proxy and secondary equal allocation among nonempty clusters are explicit **proxy bookkeeping choices**. The unchanged project proxy max(0,n_j R_j - 7sqrt(n_j log2(2/epsilon_j))) is compared structurally, not claimed to be their composable bound. Public cluster assignments, estimated package parameters, real PE uncertainty, inherited source/retained-law limitations and a DM finite-size proof remain unresolved.

Equation numbering above refers to the arXivPDFs; HTML conversion/journal layout can differ. Primary sources were read independently during this task; no security certificate follows from the literature audit.
