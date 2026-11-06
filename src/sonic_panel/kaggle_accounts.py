"""Select an external credential profile and verify its personal Kaggle identity."""

import json
import os
from pathlib import Path


def authenticate(account="aajayagh"):
    directory = Path.home() / ".config/sc203"
    profiles = json.loads((directory / "kaggle-profiles.json").read_text())
    token_name = profiles["accounts"][account]["token_file"]
    if Path(token_name).name != token_name:
        raise ValueError("Credential must be a filename inside the external profile directory")
    credential = directory / token_name
    if credential.stat().st_mode & 0o077:
        raise ValueError("Credential file must only be readable by its owner")
    os.environ["KAGGLE_API_TOKEN"] = credential.read_text().strip()
    from kaggle import api

    # Reauthenticate even when the SDK was imported earlier in this process.
    api.authenticate()
    require_identity(api, account)
    return api


def require_identity(api, account):
    if api.config_values.get(api.CONFIG_NAME_USER) != account:
        raise ValueError("Authenticated Kaggle username differs from the requested personal account")


def sources_for(account, mapping=None, resume_kernel=None, resume_dataset=None):
    if resume_kernel and resume_dataset:
        raise ValueError("Use exactly one carry source")
    if mapping is None:
        if account != "aajayagh":
            raise ValueError("A verified personal asset mapping is required for this account")
        mapping = {"account": account, "status": "verified_private",
                   "dataset_sources": ["aajayagh/sc203-frozen-assets-20261104",
                                       "aajayagh/sc203-resume-dev-complete-20261104"],
                   "kernel_sources": ["aajayagh/sc203-v5-offline-assets-20261106-a1"]}
    if mapping["account"] != account or mapping["status"] != "verified_private":
        raise ValueError("Asset mapping is not verified for the selected account")
    datasets = list(mapping["dataset_sources"])
    kernels = list(mapping["kernel_sources"])
    if resume_kernel:
        kernels.append(resume_kernel)
    if resume_dataset:
        datasets.append(resume_dataset)
    if any(ref.split("/")[0] != account or len(ref.split("/")) != 2
           for ref in datasets + kernels):
        raise ValueError("All asset and carry sources must belong to the selected personal account")
    return datasets, kernels
