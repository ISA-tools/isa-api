from unittest import TestCase
from unittest.mock import patch

from isatools.model.factor_value import FactorValue, StudyFactor
from isatools.model.loader_indexes import loader_states as indexes
from isatools.model.ontology_annotation import OntologyAnnotation


class TestStudyFactor(TestCase):
    def setUp(self):
        self.study_factor = StudyFactor(id_="id")

    def test_init(self):
        self.assertEqual(self.study_factor.id, "id")
        study_factor = StudyFactor(id_="id", name="name", factor_type="term")
        self.assertTrue(study_factor.id == "id")
        self.assertTrue(study_factor.name == "name")
        self.assertTrue(study_factor.factor_type == "term")

    def test_name(self):
        self.assertTrue(self.study_factor.name == "")
        self.study_factor.name = "name"
        self.assertTrue(self.study_factor.name == "name")

        with self.assertRaises(AttributeError) as context:
            self.study_factor.name = 1
        self.assertTrue("StudyFactor.name must be a str or None; got 1:<class 'int'>" in str(context.exception))

    def test_factor_type(self):
        self.assertTrue(self.study_factor.factor_type.term == "")
        self.assertTrue(isinstance(self.study_factor.factor_type, OntologyAnnotation))
        self.study_factor.factor_type = OntologyAnnotation(term="term")
        self.assertTrue(self.study_factor.factor_type.term == "term")

        with self.assertRaises(AttributeError) as context:
            self.study_factor.factor_type = 1
        self.assertTrue(
            "StudyFactor.factor_type must be a OntologyAnnotation or None; got 1:<class 'int'>"
            in str(context.exception)
        )

    def test_repr(self):
        expected_repr = (
            "isatools.model.StudyFactor(name='', factor_type=isatools.model.OntologyAnnotation(term='', "
            "term_source=None, term_accession='', comments=[]), comments=[])"
        )
        self.assertTrue(repr(self.study_factor) == expected_repr)
        self.assertTrue(hash(self.study_factor) == hash(expected_repr))

    def test_str(self):
        expected_str = "StudyFactor(\n\tname=\n\tfactor_type=\n\tcomments=0 Comment objects\n)"
        self.assertEqual(str(self.study_factor), expected_str)

    def test_equalities(self):
        second_study_factor = StudyFactor(id_="id", name="name", factor_type="term")
        third_study_factor = StudyFactor(id_="id", name="name", factor_type="term")
        self.assertTrue(second_study_factor == third_study_factor)
        self.assertTrue(second_study_factor != self.study_factor)

    def test_dict(self):
        factor_type = OntologyAnnotation(term="term", id_="factor_type_id")
        study_factor = StudyFactor(id_="study_factor_id", name="name", factor_type=factor_type)
        expected_dict = {
            "@id": "study_factor_id",
            "factorName": "name",
            "factorType": {
                "@id": "factor_type_id",
                "annotationValue": "term",
                "termSource": "",
                "termAccession": "",
                "comments": [],
            },
            "comments": [],
        }
        self.assertEqual(study_factor.to_dict(), expected_dict)
        study_factor = StudyFactor()
        study_factor.from_dict(expected_dict)
        self.assertEqual(study_factor.to_dict(), expected_dict)


class TestFactorValue(TestCase):
    def setUp(self):
        self.factor_value = FactorValue(
            factor_name=StudyFactor(name="Control"), value=12, unit=OntologyAnnotation(term="mg")
        )

    def test_factor_name(self):
        self.assertTrue(isinstance(self.factor_value.factor_name, StudyFactor))
        self.assertEqual(self.factor_value.factor_name.name, "Control")

        with self.assertRaises(AttributeError) as context:
            self.factor_value.factor_name = 1
        self.assertTrue(
            "FactorValue.factor_name must be a StudyFactor or None; got 1:<class 'int'>" in str(context.exception)
        )

    def test_value(self):
        self.assertEqual(self.factor_value.value, 12)
        self.factor_value.value = 13
        self.assertEqual(self.factor_value.value, 13)

        with self.assertRaises(AttributeError) as context:
            self.factor_value.value = {}
        self.assertTrue(
            "FactorValue.value must be a string, numeric, an OntologyAnnotation, or None; "
            "got {}:<class 'dict'>" in str(context.exception)
        )

    def test_unit(self):
        self.assertTrue(isinstance(self.factor_value.unit, OntologyAnnotation))
        self.assertEqual(self.factor_value.unit.term, "mg")

        with self.assertRaises(AttributeError) as context:
            self.factor_value.unit = 1
        self.assertTrue(
            "FactorValue.unit must be an OntologyAnnotation, o string, or None; got 1:<class 'int'>"
            in str(context.exception)
        )

    def test_repr(self):
        self.maxDiff = None
        factor_name_str = (
            "isatools.model.StudyFactor(name='Control', factor_type=isatools.model.OntologyAnnotation("
            "term='', term_source=None, term_accession='', comments=[]), comments=[])"
        )
        unit_str = "isatools.model.OntologyAnnotation(term='mg', term_source=None, term_accession='', comments=[])"
        expected_str = f"isatools.model.FactorValue(factor_name={factor_name_str}, value=12, unit={unit_str})"
        self.assertEqual(repr(self.factor_value), expected_str)
        self.assertEqual(hash(self.factor_value), hash(expected_str))

    def test_str(self):
        expected_str = "FactorValue(\n\tfactor_name=Control\n\tvalue=12\n\tunit=mg\n)"
        self.assertEqual(str(self.factor_value), expected_str)

    def test_equalities(self):
        second_factor_value = FactorValue(
            factor_name=StudyFactor(name="Control"), value=12, unit=OntologyAnnotation(term="mg")
        )
        third_factor_value = FactorValue(
            factor_name=StudyFactor(name="Control"), value=13, unit=OntologyAnnotation(term="mg")
        )
        self.assertTrue(second_factor_value != third_factor_value)
        self.assertTrue(second_factor_value == self.factor_value)

    @patch("isatools.model.factor_value.uuid4", return_value="test_uuid")
    def test_to_dict(self, mock_uuid):
        first_factor_value = FactorValue(
            factor_name=StudyFactor(name="test_factor_name", id_="#factor/0"),
            value=OntologyAnnotation(term="test_value", id_="#factor_value/0"),
            unit=OntologyAnnotation(term="test_unit", id_="#ontology_annotation/0"),
        )
        second_factor_value = FactorValue(factor_name=StudyFactor(name="factor_name1", id_="#factor/1"), unit="unit1")
        expected_dict = {
            "category": {"@id": "#factor/0"},
            "value": {
                "@id": "#factor_value/0",
                "annotationValue": "test_value",
                "termSource": "",
                "termAccession": "",
                "comments": [],
            },
            "unit": {"@id": "#ontology_annotation/0"},
        }
        self.assertEqual(first_factor_value.to_dict(), expected_dict)

        expected_dict = {
            "category": {"@id": "#factor/1"},
            "value": "",
            "unit": {"@id": "#ontology_annotation/" + mock_uuid.return_value},
        }
        self.assertEqual(second_factor_value.to_dict(), expected_dict)

    def test_from_dict(self):
        expected_dict = {
            "category": {"@id": "factor0"},
            "value": {
                "@id": "factor_value0",
                "annotationValue": "test_value",
                "termSource": "",
                "termAccession": "",
                "comments": [],
            },
        }
        indexes.factors = {"factor0": StudyFactor(id_="factor0")}
        factor_value = FactorValue()
        factor_value.from_dict(expected_dict)
        self.assertEqual(factor_value.to_dict(), expected_dict)

        expected_dict = {"category": {"@id": "factor0"}, "value": 123, "unit": {"@id": "unit1"}}
        indexes.units = {"unit1": OntologyAnnotation(id_="unit1", term="mg")}
        factor_value = FactorValue()
        factor_value.from_dict(expected_dict)
        self.assertEqual(factor_value.to_dict(), expected_dict)

        expected_dict["unit"] = {}
        factor_value.from_dict(expected_dict)
        self.assertIsNone(factor_value.unit)

        expected_dict = {"category": {"@id": "factor0"}, "value": [123], "unit": {"@id": "unit1"}}
        with self.assertRaises(IOError) as context:
            factor_value.from_dict(expected_dict)
        self.assertEqual(str(context.exception), "Unexpected type in factor value")

        expected_dict["value"] = "abc"
        factor_value.from_dict(expected_dict)
        self.assertEqual(factor_value.value, "abc")
        self.assertIsNone(factor_value.unit)

    def test_to_dict_zero_value_is_preserved(self):
        factor = StudyFactor(name="dose", id_="#factor/0")
        unit = OntologyAnnotation(term="mg", id_="#ontology_annotation/0")
        for zero, unit_arg in ((0, None), (0, unit), (0.0, unit)):
            with self.subTest(zero=zero, has_unit=unit_arg is not None):
                fv = FactorValue(factor_name=factor, value=zero, unit=unit_arg)
                d = fv.to_dict()
                self.assertEqual(d["value"], zero)
                self.assertIs(type(d["value"]), type(zero))
                if unit_arg is not None:
                    self.assertEqual(d["unit"], {"@id": "#ontology_annotation/0"})
                else:
                    self.assertNotIn("unit", d)

    def test_from_dict_zero_value_is_preserved(self):
        factor = StudyFactor(id_="#factor/0", name="dose")
        unit = OntologyAnnotation(id_="#ontology_annotation/0", term="mg")
        stale_unit = OntologyAnnotation(id_="#ontology_annotation/stale", term="ml")
        with (
            patch.object(indexes, "factors", {"#factor/0": factor}),
            patch.object(indexes, "units", {"#ontology_annotation/0": unit}),
        ):
            cases = (
                (0, "omitted", None),
                (0, "present", unit),
                (0.0, "present", unit),
            )
            for zero, unit_mode, expected_unit in cases:
                with self.subTest(zero=zero, unit_mode=unit_mode):
                    data = {"category": {"@id": "#factor/0"}, "value": zero}
                    if unit_mode == "present":
                        data["unit"] = {"@id": "#ontology_annotation/0"}
                    fv = FactorValue(unit=stale_unit)
                    fv.from_dict(data)
                    self.assertEqual(fv.value, zero)
                    self.assertIs(type(fv.value), type(zero))
                    self.assertEqual(fv.unit, expected_unit)
                    self.assertEqual(fv.to_dict(), data)

    def test_from_dict_malformed_unit_raises_type_error(self):
        # Guard that the narrow `except KeyError` unit lookup stays unchanged.
        factor = StudyFactor(id_="#factor/0", name="dose")
        with patch.object(indexes, "factors", {"#factor/0": factor}):
            for value in (12, 0):
                for malformed_unit in (None, "mg", [], {"@id": []}):
                    with self.subTest(value=value, malformed_unit=malformed_unit):
                        fv = FactorValue()
                        data = {
                            "category": {"@id": "#factor/0"},
                            "value": value,
                            "unit": malformed_unit,
                        }
                        with self.assertRaises(TypeError):
                            fv.from_dict(data)

    def test_none_empty_and_falsy_non_numeric_values_unchanged(self):
        factor = StudyFactor(id_="#factor/0", name="dose")
        incoming_unit = OntologyAnnotation(id_="#ontology_annotation/0", term="mg")
        existing_unit = OntologyAnnotation(id_="#ontology_annotation/existing", term="ml")
        for val in (None, "", False):
            with self.subTest(direction="to_dict", val=val):
                fv = FactorValue(factor_name=factor, value=val)
                self.assertEqual(fv.to_dict()["value"], "")
        with (
            patch.object(indexes, "factors", {"#factor/0": factor}),
            patch.object(indexes, "units", {"#ontology_annotation/0": incoming_unit}),
        ):
            for skipped in (None, "", False, {}, []):
                with self.subTest(direction="from_dict", skipped=skipped):
                    fv = FactorValue(factor_name=factor, value=99, unit=existing_unit)
                    fv.from_dict(
                        {"category": {"@id": "#factor/0"}, "value": skipped, "unit": {"@id": "#ontology_annotation/0"}}
                    )
                    self.assertEqual(fv.value, 99)
                    self.assertIs(fv.unit, existing_unit)
