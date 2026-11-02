---
task_categories:
- audio-to-audio
tags:
- source-separation
pretty_name: MUSDB25
---
# Dataset Card for MUSDB25 (Alpha Release)

This is an **alpha release** of the MUSDB25 dataset, a fully multitrack recreation of MUSDB18. 
The goal is to have a **linearly summable** multitrack dataset for source separation that remains compatible with MUSDB18. 
For the current alpha release, almost 100 out of 150 are more or less almost exactly compatible, but the quality and usability of the individual tracks still vary.

**Please feel free to open issues or discussion to provide feedback on the current release.**

## License

Restricted. **Strictly for Non-Commercial Research and Educational Uses Only**

## Details
See `information.pdf`. 

## Folder Structure

```
.
└── ./
    └── {file_id}/
        ├── raws.npz/
        │   ├── vocals/{track_id}
        │   ├── ...
        │   ├── drums/{track_id}
        │   ├── ...
        │   ├── bass/{track_id}
        │   ├── ...
        │   ├── other/{track_id}
        │   └── ...
        └── {file_id}_METADATA.yaml
```

Each `raws.npz` files contain multiple array, each representing the transformed version of the raw tracks. 
Note that some of them have ranges that are outside [-1, 1), hence the npz format rather than the usual audio format.

The metadata file follows the MedleyDB format. 
The instrument names and stem names for the portion of the dataset that were not from MedleyDB had to be automatically inferred with some manual intervention.
They are currently not quite fully aligned and organized consistently. Any feedback is welcome. 