# Related work

Music source restoration (MSR) targets unprocessed instruments, while conventional
music source separation (MSS) usually compares estimates against released, already
processed stems. RawStems and the MSR formulation make this distinction explicit
\cite{msr}; MSRBench supplies professionally mixed raw/processed pairs
\cite{msrbench}. The challenge summary reports both objective and subjective
evaluations \cite{challenge}, but neither the abstract nor a numeric file label
establishes the independent song identity required by our paired design.
MoisesDB expands source taxonomies \cite{moisesdb}, whereas MUSDB18-HQ is a useful
named-song MSS resource with component-specific rights \cite{musdb}.

The restoration-before/after-separation idea is already represented by the
sequential X-LANCE system \cite{xlance} and Restore, Separate, Restore
\cite{restoreseparate}. Our proposed contribution is narrower: a controlled study
of when a fixed restoration pipeline changes a fixed separator's output, with
held-out-song gate selection and explicit failure reporting. The present pilot
does not establish that contribution; there is no locked gate or independent
confirmatory cohort yet. In particular, a system-level leaderboard result does
not establish the marginal value of any one restoration stage.

Separator design ranges from early waveform Demucs variants
\cite{demucs,demucs_waveform}, hybrid waveform/spectrogram processing
\cite{hybrid,htdemucs}, and the Open-Unmix reference implementation
\cite{openunmix}, to band-split recurrent and transformer models
\cite{bsrnn,bsroformer} and sparse frequency compression \cite{scnet}.
These differences motivate more than one separator, but pretrained systems
also differ in their training music. A comparison of frozen checkpoints cannot
isolate architecture or certify independence from checkpoint training data.

Speech enhancement offers waveform denoising \cite{speechdemucs} and efficient
deep filtering \cite{dfnet,dfnettwo}. Their abstracts support the availability
of such approaches, not their suitability for preserving music. Transferring
speech priors to singing or accompaniment can suppress desired structure.
Dereverberation is particularly target-dependent: removing room energy can be
consistent with a dry target and inconsistent with a processed MSS target.
NARA-WPE estimates late reverberation by delayed linear prediction
\cite{nara}. Its early-speech signal model is a useful independent restoration
baseline, but its transfer to processed music targets remains an empirical question.

Evaluation needs both numerical and perceptual discipline. BSS_eval is a
historical evaluation reference \cite{bss_eval}; its methodological details
were not inferred from publisher metadata. SI-SDR was motivated by failures
of flexible distortion measures \cite{sisdr}, yet it is not a listening score.
ViSQOL includes an audio mode \cite{visqol}; CDPAM, NISQA and DNSMOS have
different training objectives and domain limitations
\cite{cdpam,nisqa,dnsmos}. We have not run those metrics in this pilot.
The ITU recommendation provides context for a future listening study
\cite{mushra}, not listener results for this work.

Our prospective analysis uses equal weight per verified song and resamples
whole songs; Efron's abstract supplies the general resampling context
\cite{efron}. The Wilcoxon bibliographic record is included for the inherited
rank-test protocol \cite{wilcoxon}, without claiming a full-method reading.
Unresolved identity, checkpoint contamination, metric disagreement and lack
of listening data jointly limit the current evidence. A larger count of
augmented clips cannot resolve these limitations.
