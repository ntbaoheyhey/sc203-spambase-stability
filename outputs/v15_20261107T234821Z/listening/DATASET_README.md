---
language:
- en
task_categories:
- audio-to-audio
tags:
- audio-enhancement
- audio-restoration
pretty_name: SonicMaster Dataset
license: cc-by-2.0
size_categories:
- 100K<n<1M
annotations_creators:
- expert-generated
- machine-generated
source_datasets:
- original
multilinguality:
- monolingual
dataset_info:
  features:
  - name: id
    dtype: string
  - name: input_flac
    dtype: Audio
  - name: input_sr
    dtype: int32
  - name: gt_flac
    dtype: Audio
  - name: gt_sr
    dtype: int32
  - name: meta
    dtype: string
  splits:
  - name: train
configs:
- config_name: default
  data_files:
  - split: train
    path: data/*.parquet
---

The SonicMaster dataset is a large collection of paired degraded and high-quality music tracks, introduced in the paper [SonicMaster: Towards Controllable All-in-One Music Restoration and Mastering](https://huggingface.co/papers/2508.03448).

This dataset was constructed by applying nineteen degradation functions belonging to five enhancement groups: equalization, dynamics, reverb, amplitude, and stereo. It is designed to train unified generative models for music restoration and mastering. The original music files were sourced from the Jamendo dataset. 

Project page: https://amaai-lab.github.io/SonicMaster/

The dataset contains the following files/features for each instance, as listed in the `.json` files: 
- `id`: id
- `input_flac`: degraded music (points to parquet files)
- `gt_flac`: original (high quality) music (points to parquet files)
- `input_sr`: sample rate of degraded music
- `gt_sr`: sample rate of original music
- `meta`: dictionary that includes:
  - `id`: id
  - `name`: song name
  - `duration`: length in seconds
  - `genres`: list of genres the music belongs to
  - `vocalinstrumental`: if instrumental or has vocals
  - `gender`: gender of vocals
  - `vartags`: free tags
  - `scores`: for Content Enjoyment, Content Usefulness, Production Complexity, and Production Quality
  - `genre_group`: chill"
  - "clip_start`: start of the 30s clip
  - `clip_end`: end time of the 30s clip
  - `source_id`: jamendo ID
  - `degradations`: which groups of degradations were applied
  - `degradations_specifics`: which of the 19 degredation functions were applied
  - `prompt`: caption one could give to get the original audio, e.g. "Give this song a punch! This audio was recorded with a phone, can you fix that, please?",
  - `alt_prompt`: second possible prompt
  - `degradation_tracking`: specifics about applied degradation functions
  - `Dynamics`: which types of dynamic changes are required to reconstruct the original song 
  - `Reverb`: which types of reverb changes are required to reconstruct the original song
  - `Amplitude`: which types of amplitude changes are required to reconstruct the original song
  - `Stereo`: which types of stereo changes are required to reconstruct the original song
  - `hidden_clipping`: does the degraded music contain clipping? 
  - `split`: whether this belongs to the training or test set

## Reference

If you use this data, please cite the [original paper](https://huggingface.co/papers/2508.03448): 

```
@inproceedings{melechovsky2026sonicmaster,
  title     = {{SonicMaster}: Towards Controllable All-in-One Music Restoration and Mastering},
  author    = {Melechovsky, Jan and Mehrish, Ambuj and Herremans, Dorien},
  booktitle = {Proceedings of the 43rd International Conference on Machine Learning},
  year      = {2026},
  address   = {Seoul, South Korea}
}
```