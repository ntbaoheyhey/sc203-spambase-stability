"""Fixed v5 metric recipes, evaluated on the registered common prefix."""

import librosa
import numpy as np

from sonic_refine.metrics import mel_ssim


def paired_metrics(audio, target):
    audio = np.asarray(audio)
    target = np.asarray(target)
    if audio.shape != target.shape or audio.ndim != 2 or audio.shape[0] != 2:
        raise ValueError("Metrics require equally sized stereo arrays")
    if not np.isfinite(audio).all() or not np.isfinite(target).all():
        raise ValueError("Metric inputs must be finite")
    audio64 = audio.astype(np.float64)
    target64 = target.astype(np.float64)
    losses = []
    spectral_distances = []
    for size in (512, 1024, 2048):
        estimate = np.abs(librosa.stft(audio64, n_fft=size, hop_length=size // 4,
                                      window="hann", center=True, pad_mode="reflect"))
        reference = np.abs(librosa.stft(target64, n_fft=size, hop_length=size // 4,
                                       window="hann", center=True, pad_mode="reflect"))
        for channel in range(2):
            estimate_magnitude = np.maximum(estimate[channel], 1e-7)
            reference_magnitude = np.maximum(reference[channel], 1e-7)
            convergence = np.linalg.norm(estimate_magnitude - reference_magnitude)
            convergence /= np.linalg.norm(reference_magnitude)
            log_difference = np.mean(np.abs(np.log(estimate_magnitude) -
                                            np.log(reference_magnitude)))
            losses.append((convergence + log_difference) / 2)
        if size == 2048:
            estimate_db = 10 * np.log10(np.maximum(estimate ** 2, 1e-10))
            reference_db = 10 * np.log10(np.maximum(reference ** 2, 1e-10))
            spectral_distances = np.sqrt(np.mean((estimate_db - reference_db) ** 2, axis=-2))

    reference_vector = (target64 - target64.mean(axis=1, keepdims=True)).reshape(-1)
    estimate_vector = (audio64 - audio64.mean(axis=1, keepdims=True)).reshape(-1)
    energy = np.dot(reference_vector, reference_vector)
    if energy < 1e-12:
        si_sdr, si_status = None, "undefined_silent_target"
    elif np.array_equal(audio, target):
        si_sdr, si_status = 100.0, "positive_infinity_capped"
    else:
        projection = reference_vector * (np.dot(estimate_vector, reference_vector) / (energy + 1e-12))
        residual = estimate_vector - projection
        ratio = (np.dot(projection, projection) + 1e-12) / (np.dot(residual, residual) + 1e-12)
        si_sdr, si_status = min(100.0, float(10 * np.log10(ratio))), "finite_capped_at_100"
    return {
        "mel_ssim": mel_ssim(audio, target),
        "mr_stft": float(np.mean(losses)),
        "lsd": float(np.mean(spectral_distances)),
        "si_sdr": si_sdr,
        "si_sdr_status": si_status,
    }


def psd_sqrt(matrix):
    values, vectors = np.linalg.eigh((matrix + matrix.T) / 2)
    tolerance = np.finfo(np.float64).eps * len(values) * max(float(values.max()), 1.0) * 10
    if values.min() < -max(tolerance, 1e-12):
        raise ValueError("Covariance matrix is not positive semidefinite")
    # Rank-deficient sample covariances have roundoff-scale positive eigenvalues.
    values[values < tolerance] = 0
    return (vectors * np.sqrt(values)) @ vectors.T


def frechet_distance(embeddings, reference_embeddings):
    embeddings = np.asarray(embeddings, dtype=np.float64)
    reference_embeddings = np.asarray(reference_embeddings, dtype=np.float64)
    if embeddings.ndim != 2 or embeddings.shape != reference_embeddings.shape or len(embeddings) < 2:
        raise ValueError("FAD requires matching embedding matrices with at least two sources")
    if not np.isfinite(embeddings).all() or not np.isfinite(reference_embeddings).all():
        raise ValueError("FAD embeddings must be finite")
    delta = embeddings.mean(axis=0) - reference_embeddings.mean(axis=0)
    covariance = np.cov(embeddings, rowvar=False, ddof=1)
    reference_covariance = np.cov(reference_embeddings, rowvar=False, ddof=1)
    root = psd_sqrt(covariance)
    cross_root = psd_sqrt(root @ reference_covariance @ root)
    value = np.dot(delta, delta) + np.trace(covariance + reference_covariance - 2 * cross_root)
    if value < -1e-7:
        raise ValueError("FAD is negative beyond numerical tolerance")
    return max(0.0, float(value))


def mono_48k(audio):
    return librosa.resample(np.asarray(audio, dtype=np.float32).mean(axis=0),
                            orig_sr=44100, target_sr=48000, res_type="soxr_hq")


def clap_embedding(model, audio):
    mono = mono_48k(audio)
    crops = np.zeros((3, 480000), dtype=np.float32)
    for index in range(3):
        crop = mono[index * 480000:(index + 1) * 480000]
        crops[index, :len(crop)] = crop
    embeddings = model.get_audio_embedding_from_data(crops, use_tensor=False)
    embeddings = np.asarray(embeddings, dtype=np.float64)
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    if embeddings.shape[0] != 3 or not np.isfinite(embeddings).all() or np.any(norms == 0):
        raise ValueError("Invalid CLAP embeddings")
    return (embeddings / norms).mean(axis=0)
