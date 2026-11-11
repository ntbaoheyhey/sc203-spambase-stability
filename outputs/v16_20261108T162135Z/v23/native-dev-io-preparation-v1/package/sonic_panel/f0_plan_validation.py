"""Training-plan provenance for original GPU and certified CPU F0 results."""
from sonic_panel.paired_decoder_training import validate_matched_plans
from sonic_panel.cpu_f0_budget import validate_cpu_matched_plans


def validate_evaluation_training_plans(plans):
    if set(plans) != {'FGD', 'DFT'}:
        raise ValueError('Both independently bound training plans required')
    devices = {plan['execution'].get('device', 'cuda') for plan in plans.values()}
    if devices == {'cuda'}:
        return validate_matched_plans(plans)
    if devices != {'cpu'}:
        raise ValueError('Mixed or unsupported training devices')
    if not all('original_plan' in plan for plan in plans.values()):
        raise ValueError('CPU recovery must bind the original matched GPU plans')
    originals = {arm: plan['original_plan'] for arm, plan in plans.items()}
    if any(plan['execution'].get('device', 'cuda') != 'cuda' for plan in originals.values()):
        raise ValueError('CPU recovery ancestry must be the original GPU plans')
    validate_matched_plans(originals)
    return validate_cpu_matched_plans(plans)
