"""Kaggle-only checks of the new reservation boundary, with synthetic metadata."""
import copy
import unittest
from unittest.mock import patch

from test_blend_request_plan import fixture, h
from sonic_panel.blend_parallel_render import verify_partition


class RenderBoundary(unittest.TestCase):
    def make(self):
        args = fixture()
        reservation = dict(status='RESERVED_UNSUBMITTED_BLEND_SUFFIX', retained_owners=args[2],
            render_jobs=[dict(name=b['owner'], sample_ids=[r['sample_id'] for r in b['rows']]) for b in args[3]])
        pins = {name: dict(path=name, sha256=h(name)) for name in ['manifest', 'ownership_plan', 'render_reservation']}
        reservation.update(manifest=pins['manifest'], original_plan=pins['ownership_plan'])
        values = dict(manifest=args[0], ownership_plan=args[1], render_reservation=reservation)
        spec = dict(pins, render_owner='render-62', rows=[r for r in args[0]['rows'] if r['source_id'] == '62'])
        return spec, values, {r['id']: r for r in args[0]['rows']}

    def test_original_manifest_and_reserved_subset_only(self):
        spec, values, rows = self.make()
        before = copy.deepcopy((spec, values, rows))
        with patch('sonic_panel.blend_parallel_render.pinned_json', side_effect=lambda pin: values[pin['path']]):
            verify_partition(spec, rows)
        self.assertEqual(before, (spec, values, rows))

    def test_ancestry_subset_and_manifest_changes_refused(self):
        for change in ['ancestry', 'subset', 'manifest']:
            spec, values, rows = self.make()
            if change == 'ancestry': values['render_reservation']['original_plan'] = dict(path='other', sha256=h('other'))
            elif change == 'subset': spec['rows'].pop()
            else: rows.pop(next(iter(rows)))
            with patch('sonic_panel.blend_parallel_render.pinned_json', side_effect=lambda pin: values[pin['path']]):
                with self.assertRaises(ValueError): verify_partition(spec, rows)


if __name__ == '__main__':
    unittest.main()
