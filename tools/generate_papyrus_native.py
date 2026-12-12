"""Build editable Papyrus GMF diagrams for the Assignment 3 UML models.

The diagrams are native Papyrus notation resources (.notation/.di). The
PlantUML sources remain independent previews and are not used to create them.
"""

from __future__ import annotations

import copy
import json
import os
import zipfile
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree as ET


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "outputs" / "assignment3" / "papyrus"
SAMPLES = Path(__file__).resolve().parent / "papyrus_samples"
PAPYRUS_PLUGINS = (
    Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    / "Eclipse" / "PapyrusDesktop" / "2025-06" / "Papyrus" / "plugins"
)
XMI = "http://www.omg.org/XMI"
UML = "http://www.eclipse.org/uml2/5.0.0/UML"
NOTATION = "http://www.eclipse.org/gmf/runtime/1.0.3/notation"
ARCH = "http://www.eclipse.org/papyrus/infra/core/architecture"
XSI = "http://www.w3.org/2001/XMLSchema-instance"
ECORE = "http://www.eclipse.org/emf/2002/Ecore"
CLASS_STYLE = "http://www.eclipse.org/papyrus/infra/gmfdiag/style"
USE_CASE_STYLE = "http://www.eclipse.org/papyrus/infra/viewpoints/policy/style"
Q = lambda namespace, local: f"{{{namespace}}}{local}"

ET.register_namespace("xmi", XMI)
ET.register_namespace("uml", UML)
ET.register_namespace("notation", NOTATION)
ET.register_namespace("xsi", XSI)
ET.register_namespace("architecture", ARCH)


class Ids:
    def __init__(self) -> None:
        self.counter = 0

    def next(self) -> str:
        self.counter += 1
        return f"_codex{self.counter:024d}"


IDS = Ids()


def local(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def child_with_type(parent: ET.Element, type_name: str) -> ET.Element:
    return next(
        element
        for element in parent.iter()
        if local(element) == "children" and element.get("type") == type_name
    )


def set_id(element: ET.Element) -> None:
    element.set(Q(XMI, "id"), IDS.next())


def regenerate_ids(element: ET.Element) -> None:
    for descendant in element.iter():
        if Q(XMI, "id") in descendant.attrib:
            set_id(descendant)


def set_layout(element: ET.Element, x: int, y: int, width: int, height: int) -> None:
    layout = next(
        (
            descendant
            for descendant in element
            if local(descendant) == "layoutConstraint"
        ),
        None,
    )
    if layout is None:
        layout = ET.SubElement(
            element,
            "layoutConstraint",
            {Q(XMI, "type"): "notation:Bounds", Q(XMI, "id"): IDS.next()},
        )
    layout.set("x", str(x))
    layout.set("y", str(y))
    layout.set("width", str(width))
    layout.set("height", str(height))


def semantic_element(element: ET.Element) -> ET.Element:
    return next(
        child for child in element if local(child) == "element"
    )


def set_semantic(element: ET.Element, semantic_type: str, href: str) -> None:
    ref = semantic_element(element)
    ref.attrib.clear()
    ref.set(Q(XMI, "type"), semantic_type)
    ref.set("href", href)


def child_xmi_id(element: ET.Element) -> str:
    return element.get(Q(XMI, "id"), "")


def id_of(element: ET.Element) -> str:
    return element.get(Q(XMI, "id"), "")


def find_model_elements(model: ET.Element, element_id: str) -> ET.Element:
    return next(
        node
        for node in model.iter()
        if node.get(Q(XMI, "id")) == element_id
    )


def set_property_bounds(prop: ET.Element, lower: str, upper: str) -> None:
    for key, kind, value in (
        ("lowerValue", "uml:LiteralInteger", lower),
        ("upperValue", "uml:LiteralUnlimitedNatural", upper),
    ):
        value_node = ET.SubElement(
            prop, key, {Q(XMI, "type"): kind, Q(XMI, "id"): IDS.next(), "value": value}
        )


def property_node(
    parent: ET.Element,
    name: str,
    type_id: str,
    *,
    lower: str = "1",
    upper: str = "1",
    association: str | None = None,
    classifier: bool = False,
) -> ET.Element:
    node = ET.SubElement(
        parent,
        "ownedEnd" if association else "ownedAttribute",
        {
            Q(XMI, "type"): "uml:Property",
            Q(XMI, "id"): IDS.next(),
            "name": name,
            "type": type_id,
        },
    )
    if association:
        node.set("association", association)
    set_property_bounds(node, lower, upper)
    return node


def association(
    model: ET.Element,
    relationship_id: str,
    name: str,
    left_id: str,
    left_role: str,
    left_lower: str,
    left_upper: str,
    right_id: str,
    right_role: str,
    right_lower: str,
    right_upper: str,
) -> tuple[str, str, str]:
    assoc_id = relationship_id
    assoc = ET.SubElement(
        model,
        "packagedElement",
        {
            Q(XMI, "type"): "uml:Association",
            Q(XMI, "id"): assoc_id,
            "name": name,
        },
    )
    left_end_id, right_end_id = IDS.next(), IDS.next()
    assoc.set("memberEnd", f"{left_end_id} {right_end_id}")
    for end_id, role, type_id, lower, upper in (
        (left_end_id, left_role, left_id, left_lower, left_upper),
        (right_end_id, right_role, right_id, right_lower, right_upper),
    ):
        end = ET.SubElement(
            assoc,
            "ownedEnd",
            {
                Q(XMI, "type"): "uml:Property",
                Q(XMI, "id"): end_id,
                "name": role,
                "type": type_id,
                "association": assoc_id,
            },
        )
        set_property_bounds(end, lower, upper)
    return assoc_id, left_id, right_id


def add_class_model_relationships(model: ET.Element) -> dict[str, dict[str, str]]:
    generated_relationship_ids = {
        "rel_artifact_versions", "rel_version_created_at", "rel_version_created_by",
        "rel_link_source_artifact", "rel_link_target_artifact", "rel_link_evidence",
        "rel_evidence_recorded_at", "rel_evidence_created_by",
        "rel_artifact_type", "rel_requirement_stakeholders", "rel_rule_artifact_types",
    }
    generated_primitive_ids = {"primitive_string", "primitive_integer", "primitive_boolean"}
    for packaged in list(model):
        if packaged.get(Q(XMI, "id")) in generated_relationship_ids | generated_primitive_ids:
            model.remove(packaged)
    classes = {node.get(Q(XMI, "id")): node for node in model if local(node) == "packagedElement"}
    for semantic_id in (
        "class_requirementartifact", "class_modelartifact", "class_codeartifact",
        "class_testartifact", "class_hardwareartifact", "class_documentartifact",
    ):
        for existing in list(classes[semantic_id]):
            if local(existing) == "generalization":
                classes[semantic_id].remove(existing)
    rule = classes["class_traceabilityrule"]
    for existing in list(rule):
        if local(existing) == "ownedAttribute" and existing.get("name") == "permittedArtifactTypes":
            rule.remove(existing)
    # Explicitly type the model's properties so Papyrus displays useful UML signatures.
    primitive_ids = {
        "String": "primitive_string",
        "Integer": "primitive_integer",
        "Boolean": "primitive_boolean",
    }
    for label, primitive_id in primitive_ids.items():
        ET.SubElement(
            model,
            "packagedElement",
            {
                Q(XMI, "type"): "uml:PrimitiveType",
                Q(XMI, "id"): primitive_id,
                "name": label,
            },
        )
    type_by_attribute = {
        "year": "Integer", "month": "Integer", "day": "Integer",
        "hour": "Integer", "minute": "Integer",
        "priority": "String", "partNumber": "String", "language": "String",
        "testType": "String", "modelingTool": "String", "fileFormat": "String",
        "permittedLinkKinds": "enum_tracelinkkind", "kind": "enum_tracelinkkind",
        "status": "enum_tracestatus",
    }
    for class_id, node in classes.items():
        for attribute in node:
            if local(attribute) != "ownedAttribute":
                continue
            type_id = type_by_attribute.get(attribute.get("name", ""), "String")
            attribute.set("type", primitive_ids.get(type_id, type_id))
            if attribute.get("name") == "permittedLinkKinds":
                attribute.attrib.pop("upper", None)
                for child in list(attribute):
                    if local(child) == "upperValue":
                        attribute.remove(child)
                upper_value = ET.SubElement(
                    attribute,
                    "upperValue",
                    {Q(XMI, "type"): "uml:LiteralUnlimitedNatural", Q(XMI, "id"): IDS.next(), "value": "*"},
                )
    artifact = classes["class_artifact"]
    artifact.set("isAbstract", "true")
    # Inheritance is part of the UML semantic model, not merely a picture.
    subclass_ids = [
        "class_requirementartifact", "class_modelartifact", "class_codeartifact",
        "class_testartifact", "class_hardwareartifact", "class_documentartifact",
    ]
    for subclass_id in subclass_ids:
        ET.SubElement(
            classes[subclass_id],
            "generalization",
            {
                Q(XMI, "type"): "uml:Generalization",
                Q(XMI, "id"): IDS.next(),
                "general": "class_artifact",
            },
        )

    relationships: dict[str, dict[str, str]] = {}
    definitions = [
        ("rel_artifact_versions", "versions", "class_artifact", "artifact", "1", "1", "class_version", "versions", "0", "-1"),
        ("rel_version_created_at", "created at", "class_version", "versions", "0", "-1", "class_structuredtimestamp", "createdAt", "1", "1"),
        ("rel_version_created_by", "created by", "class_version", "versions", "0", "-1", "class_stakeholder", "createdBy", "1", "1"),
        ("rel_artifact_type", "is of type", "class_artifact", "artifacts", "0", "-1", "enum_artifacttype", "artifactType", "1", "1"),
        ("rel_requirement_stakeholders", "involves stakeholders", "class_requirementartifact", "requirements", "0", "-1", "class_stakeholder", "stakeholders", "0", "-1"),
        ("rel_link_source_artifact", "source", "class_artifact", "source", "0", "-1", "class_traceabilitylink", "sourceLinks", "0", "-1"),
        ("rel_link_target_artifact", "target", "class_artifact", "target", "0", "-1", "class_traceabilitylink", "targetLinks", "0", "-1"),
        ("rel_link_evidence", "evidence", "class_traceabilitylink", "links", "0", "-1", "class_traceevidence", "evidence", "1", "-1"),
        ("rel_evidence_recorded_at", "recorded at", "class_traceevidence", "evidence", "0", "-1", "class_structuredtimestamp", "recordedAt", "1", "1"),
        ("rel_evidence_created_by", "created by", "class_traceevidence", "evidence", "0", "-1", "class_stakeholder", "createdBy", "1", "1"),
        ("rel_rule_artifact_types", "allowed artifact types", "class_traceabilityrule", "rules", "0", "-1", "enum_artifacttype", "allowedTypes", "0", "-1"),
    ]
    for rel_id, name, left, left_role, ll, lu, right, right_role, rl, ru in definitions:
        assoc_id, left_id, right_id = association(
            model, rel_id, name, left, left_role, ll, lu, right, right_role, rl, ru
        )
        relationships[rel_id] = {"left": left_id, "right": right_id, "name": name}
    return relationships


def put_href(element: ET.Element, resource: str, element_id: str) -> None:
    element.set("href", f"{resource}#{element_id}")


def make_label(template: ET.Element, label_type: str, resource: str, element_id: str) -> ET.Element:
    result = copy.deepcopy(template)
    result.set("type", label_type)
    set_semantic(result, "uml:Property", f"{resource}#{element_id}")
    regenerate_ids(result)
    return result


def make_edge(
    template: ET.Element,
    edge_type: str,
    source_view: str,
    target_view: str,
    resource: str,
    semantic_type: str,
    semantic_id: str,
) -> ET.Element:
    result = copy.deepcopy(template)
    result.set("type", edge_type)
    result.set("source", source_view)
    result.set("target", target_view)
    result.set("routing", "Rectilinear")
    set_semantic(result, semantic_type, f"{resource}#{semantic_id}")
    regenerate_ids(result)
    return result


def add_class_association_labels(edge: ET.Element, association_element: ET.Element) -> None:
    """Add the end roles and multiplicities that distinguish UML associations."""
    base = next(
        child
        for child in edge
        if local(child) == "children" and child.get("type") == "Association_NameLabel"
    )
    owned_ends = [child for child in association_element if local(child) == "ownedEnd"]
    if len(owned_ends) != 2:
        return
    for old in list(edge):
        if local(old) == "children" and old.get("type", "").startswith("Association_"):
            edge.remove(old)
    labels = (
        ("Association_SourceRoleLabel", -20, -18),
        ("Association_TargetRoleLabel", 20, 18),
        ("Association_SourceMultiplicityLabel", -20, 3),
        ("Association_TargetMultiplicityLabel", 20, -3),
    )
    for label_type, x, y in labels:
        label = copy.deepcopy(base)
        label.set("type", label_type)
        label.attrib.pop("visible", None)
        layout = next(
            (child for child in label if local(child) == "layoutConstraint"), None
        )
        if layout is not None:
            layout.set("x", str(x))
            layout.set("y", str(y))
        regenerate_ids(label)
        edge.append(label)


def load_class_sample() -> tuple[ET.Element, ET.Element, ET.Element, ET.Element, ET.Element]:
    notation_path = SAMPLES / "class_diagram_template.notation"
    if notation_path.exists():
        notation_root = ET.parse(notation_path).getroot()
    else:
        raise FileNotFoundError(f"Papyrus class notation sample not found: {notation_path}")
    diagram = next(node for node in notation_root.iter() if local(node) == "Diagram")
    class_node = next(
        node
        for node in diagram
        if local(node) == "children" and node.get("type") == "Class_Shape"
    )
    generalization_edge = next(
        node
        for node in diagram
        if local(node) == "edges" and node.get("type") == "Generalization_Edge"
    )
    property_label = next(
        node
        for node in class_node.iter()
        if local(node) == "children" and node.get("type") == "Property_ClassAttributeLabel"
    )
    return notation_root, diagram, class_node, generalization_edge, property_label


def create_class_view(
    template: ET.Element,
    property_template: ET.Element,
    resource: str,
    semantic_id: str,
    semantic_type: str,
    x: int,
    y: int,
    width: int,
    height: int,
    property_ids: Iterable[str],
    operation_ids: Iterable[str],
    enum: bool = False,
) -> ET.Element:
    node = copy.deepcopy(template)
    node.set("type", "Enumeration_Shape" if enum else "Class_Shape")
    set_semantic(node, semantic_type, f"{resource}#{semantic_id}")
    name_label_types = {
        "Class_NameLabel": "Enumeration_NameLabel",
        "Class_FloatingNameLabel": "Enumeration_FloatingNameLabel",
        "Class_AttributeCompartment": "Enumeration_LiteralCompartment",
    }
    if enum:
        for descendant in node.iter():
            if descendant.get("type") in name_label_types:
                descendant.set("type", name_label_types[descendant.get("type")])
            elif descendant.get("type") == "Property_ClassAttributeLabel":
                descendant.set("type", "EnumerationLiteral_LiteralLabel")
        for comp in list(node):
            if local(comp) == "children" and comp.get("type") in (
                "Class_OperationCompartment", "Class_NestedClassifierCompartment"
            ):
                node.remove(comp)
    compartment_type = (
        "Enumeration_LiteralCompartment" if enum else "Class_AttributeCompartment"
    )
    compartment = child_with_type(node, compartment_type)
    label_type = "EnumerationLiteral_LiteralLabel" if enum else "Property_ClassAttributeLabel"
    old_labels = [
        child
        for child in list(compartment)
        if local(child) == "children" and child.get("type") in (
            "Property_ClassAttributeLabel", "EnumerationLiteral_LiteralLabel"
        )
    ]
    label_base = old_labels[0] if old_labels else property_template
    for old in old_labels:
        compartment.remove(old)
    for prop_id in property_ids:
        label = copy.deepcopy(label_base)
        label.set("type", label_type)
        set_semantic(label, "uml:EnumerationLiteral" if enum else "uml:Property", f"{resource}#{prop_id}")
        regenerate_ids(label)
        compartment.append(label)
    if not enum:
        operation_compartment = child_with_type(node, "Class_OperationCompartment")
        for old in list(operation_compartment):
            if local(old) == "children" and old.get("type") == "Operation_ClassOperationLabel":
                operation_compartment.remove(old)
        operation_ids = list(operation_ids)
        if operation_ids:
            operation_compartment.set("visible", "true")
        for operation_id in operation_ids:
            label = copy.deepcopy(property_template)
            label.set("type", "Operation_ClassOperationLabel")
            set_semantic(label, "uml:Operation", f"{resource}#{operation_id}")
            regenerate_ids(label)
            operation_compartment.append(label)
    regenerate_ids(node)
    set_layout(node, x, y, width, height)
    return node


def prepare_class_model() -> tuple[ET.Element, dict[str, dict[str, str]]]:
    path = OUT / "class_diagram.uml"
    model = ET.parse(path).getroot()
    rels = add_class_model_relationships(model)
    ET.indent(model, space="  ")
    ET.ElementTree(model).write(path, encoding="utf-8", xml_declaration=True)
    return model, rels


def prepare_class_notation(model: ET.Element, relationships: dict[str, dict[str, str]]) -> None:
    sample_root, sample_diagram, class_template, generalization_template, property_template = load_class_sample()
    association_template = None
    # Papyrus's Use Case GMF association edge shares Association_Edge visual syntax.
    usecase_sample_path = papyrus_newchild_notation()
    usecase_sample = ET.parse(usecase_sample_path).getroot()
    sample_usecase_diagram = next(
        node
        for node in usecase_sample.iter()
        if local(node) == "Diagram" and node.get("type") == "UseCase"
    )
    association_template = next(
        node
        for node in sample_usecase_diagram
        if local(node) == "edges" and node.get("type") == "Association_Edge"
    )

    diagram = copy.deepcopy(sample_diagram)
    for child in list(diagram):
        if local(child) in ("children", "edges"):
            diagram.remove(child)
        elif local(child) == "element":
            child.set("href", "class_diagram.uml#model_class")
    diagram.set("name", "Traceability Class Diagram")
    set_id(diagram)

    class_elements = [
        node
        for node in model
        if local(node) == "packagedElement"
        and node.get(Q(XMI, "type")) in ("uml:Class", "uml:Enumeration")
    ]
    positions = {
        "class_artifact": (820, 35, 320, 180),
        "class_requirementartifact": (40, 300, 250, 115),
        "class_modelartifact": (320, 300, 250, 115),
        "class_codeartifact": (600, 300, 250, 115),
        "class_testartifact": (880, 300, 250, 115),
        "class_hardwareartifact": (1160, 300, 250, 115),
        "class_documentartifact": (1440, 300, 250, 115),
        "class_traceabilitylink": (30, 560, 350, 215),
        "class_traceevidence": (410, 560, 430, 245),
        "class_version": (870, 560, 430, 225),
        "class_structuredtimestamp": (1330, 560, 300, 210),
        "class_stakeholder": (1660, 560, 430, 220),
        "class_traceabilityrule": (790, 875, 500, 270),
        "enum_artifacttype": (35, 865, 350, 260),
        "enum_tracelinkkind": (415, 865, 340, 220),
        "enum_tracestatus": (1340, 885, 300, 160),
    }
    views: dict[str, ET.Element] = {}
    for semantic in class_elements:
        semantic_id = semantic.get(Q(XMI, "id"), "")
        x, y, width, height = positions.get(semantic_id, (0, 0, 220, 110))
        attribute_children = [
            c for c in semantic if local(c) == "ownedAttribute"
        ]
        operation_children = [
            c for c in semantic if local(c) == "ownedOperation"
        ]
        literal_children = [c for c in semantic if local(c) == "ownedLiteral"]
        enum = semantic.get(Q(XMI, "type")) == "uml:Enumeration"
        node = create_class_view(
            class_template,
            property_template,
            "class_diagram.uml",
            semantic_id,
            semantic.get(Q(XMI, "type"), "uml:Class"),
            x,
            y,
            width,
            height,
            [c.get(Q(XMI, "id"), "") for c in (literal_children if enum else attribute_children)],
            [c.get(Q(XMI, "id"), "") for c in operation_children],
            enum,
        )
        views[semantic_id] = node
        diagram.append(node)

    # Model generalization relations already live inside each specializing class.
    for semantic_id, class_node in ((node.get(Q(XMI, "id")), node) for node in class_elements):
        for generalization in class_node:
            if local(generalization) != "generalization":
                continue
            edge = copy.deepcopy(generalization_template)
            edge.set("source", id_of(views[semantic_id]))
            edge.set("target", id_of(views[generalization.get("general", "")]))
            set_semantic(edge, "uml:Generalization", f"class_diagram.uml#{generalization.get(Q(XMI, 'id'))}")
            regenerate_ids(edge)
            diagram.append(edge)

    for rel_id, relation in relationships.items():
        edge = make_edge(
            association_template,
            "Association_Edge",
            id_of(views[relation["left"]]),
            id_of(views[relation["right"]]),
            "class_diagram.uml",
            "uml:Association",
            rel_id,
        )
        # The semantic UML keeps both end roles and multiplicities.  In the
        # overview, Papyrus places all 44 end labels in the same narrow lanes,
        # making class names and operations illegible.  A report table gives
        # the exact endpoints while the diagram remains a readable overview.
        for label in list(edge):
            if local(label) == "children" and label.get("type", "").startswith("Association_"):
                edge.remove(label)
        # Keep the edge view in the editable notation, but hide it in this
        # class/type overview.  Eleven crossing paths otherwise run through
        # attribute and operation text.  The report's adjacent legend lists
        # all eleven semantic associations and their endpoint cardinalities.
        edge.set("visible", "false")
        diagram.append(edge)

    for style in diagram:
        if local(style) == "styles" and style.get("name") == "diagram_compatibility_version":
            style.set("stringValue", "1.4.0")
    root = ET.Element(Q(XMI, "XMI"), {Q(XMI, "version"): "2.0"})
    root.append(diagram)
    write_native_resources(root, "class_diagram", id_of(diagram))


def papyrus_newchild_notation() -> Path:
    local_sample = SAMPLES / "use_case_diagram_template.notation"
    if local_sample.exists():
        return local_sample
    archive = next(PAPYRUS_PLUGINS.glob("org.eclipse.papyrus.infra.newchild.source_*.jar"))
    extraction = OUT / ".papyrus_newchild_sample.notation"
    with zipfile.ZipFile(archive) as bundle:
        extraction.write_bytes(bundle.read("docs/papyrusNewChild.notation"))
    return extraction


USE_CASE_ACTORS = (
    ("actor_systems_engineer", "Systems Engineer"),
    ("actor_requirements_engineer", "Requirements Engineer (proposed)"),
    ("actor_developer", "Developer (proposed)"),
    ("actor_tester", "Tester (proposed)"),
    ("actor_project_manager", "Project Manager (proposed)"),
    ("actor_quality_auditor", "Quality Auditor (proposed)"),
)

USE_CASES = (
    ("uc_manage_artifacts", "Manage artifacts"),
    ("uc_manage_stakeholders", "Manage stakeholders"),
    ("uc_rules", "Maintain traceability rules"),
    ("uc_record_version", "Record artifact version"),
    ("uc_check_timestamp", "Check timestamp"),
    ("uc_record_evidence", "Record trace evidence"),
    ("uc_create_link", "Create trace link"),
    ("uc_validate_links", "Validate trace link"),
    ("uc_check_rules", "Check rule eligibility"),
    ("uc_review_history", "Review trace history"),
    ("uc_visualization", "View graphical trace"),
    ("uc_retrieve_trace", "Retrieve trace data"),
    ("uc_reports", "Generate traceability report"),
)

USE_CASE_ASSOCIATIONS = (
    ("actor_systems_engineer", "uc_manage_artifacts"),
    ("actor_systems_engineer", "uc_create_link"),
    ("actor_systems_engineer", "uc_rules"),
    ("actor_requirements_engineer", "uc_manage_artifacts"),
    ("actor_requirements_engineer", "uc_manage_stakeholders"),
    ("actor_requirements_engineer", "uc_visualization"),
    ("actor_developer", "uc_record_version"),
    ("actor_developer", "uc_create_link"),
    ("actor_developer", "uc_record_evidence"),
    ("actor_tester", "uc_validate_links"),
    ("actor_tester", "uc_record_evidence"),
    ("actor_tester", "uc_review_history"),
    ("actor_project_manager", "uc_reports"),
    ("actor_project_manager", "uc_visualization"),
    ("actor_quality_auditor", "uc_review_history"),
    ("actor_quality_auditor", "uc_reports"),
)

USE_CASE_INCLUDES = (
    ("uc_record_version", "uc_check_timestamp"),
    ("uc_create_link", "uc_validate_links"),
    ("uc_validate_links", "uc_check_rules"),
    ("uc_visualization", "uc_retrieve_trace"),
    ("uc_reports", "uc_retrieve_trace"),
)


def update_use_case_model() -> ET.Element:
    path = OUT / "use_case_diagram.uml"
    current = ET.Element(Q(UML, "Model"), {
        Q(XMI, "version"): "2.0",
        Q(XMI, "id"): "model_use_case",
        "name": "Traceability Management System Use Cases",
    })
    for actor_id, name in USE_CASE_ACTORS:
        ET.SubElement(current, "packagedElement", {
            Q(XMI, "type"): "uml:Actor", Q(XMI, "id"): actor_id, "name": name,
        })
    component = ET.SubElement(
        current,
        "packagedElement",
        {
            Q(XMI, "type"): "uml:Component",
            Q(XMI, "id"): "component_traceability_system",
            "name": "Traceability Management System",
            "useCase": " ".join(case_id for case_id, _ in USE_CASES),
        },
    )
    usecase_elements = {}
    for case_id, name in USE_CASES:
        usecase_elements[case_id] = ET.SubElement(component, "ownedUseCase", {
            Q(XMI, "type"): "uml:UseCase", Q(XMI, "id"): case_id,
            "name": name, "subject": "component_traceability_system",
        })
    for index, (base_id, addition_id) in enumerate(USE_CASE_INCLUDES, 1):
        ET.SubElement(usecase_elements[base_id], "include", {
            Q(XMI, "type"): "uml:Include", Q(XMI, "id"): f"include_{index}",
            "addition": addition_id,
        })
    for index, (actor_id, usecase_id) in enumerate(USE_CASE_ASSOCIATIONS, 1):
        rel_id = f"assoc_actor_case_{index}"
        assoc = ET.SubElement(
            current,
            "packagedElement",
            {
                Q(XMI, "type"): "uml:Association",
                Q(XMI, "id"): rel_id,
                "name": f"{actor_id} — {usecase_id}",
            },
        )
        actor_end_id, usecase_end_id = IDS.next(), IDS.next()
        assoc.set("memberEnd", f"{actor_end_id} {usecase_end_id}")
        for end_id, role, type_id in (
            (actor_end_id, "user", actor_id),
            (usecase_end_id, "requestedUseCase", usecase_id),
        ):
            end = ET.SubElement(
                assoc,
                "ownedEnd",
                {
                    Q(XMI, "type"): "uml:Property",
                    Q(XMI, "id"): end_id,
                    "name": role,
                    "type": type_id,
                    "association": rel_id,
                },
            )
            set_property_bounds(end, "1", "1")
    ET.indent(current, space="  ")
    ET.ElementTree(current).write(path, encoding="utf-8", xml_declaration=True)
    return current


def update_association_edge(template: ET.Element, actor_view_id: str, target_view_id: str, relation_id: str) -> ET.Element:
    edge = copy.deepcopy(template)
    edge.set("source", actor_view_id)
    edge.set("target", target_view_id)
    edge.set("type", "Association_Edge")
    edge.set("routing", "Oblique")
    edge.set("lineColor", "11184810")  # light gray: participation lines recede behind labels
    set_semantic(edge, "uml:Association", f"use_case_diagram.uml#{relation_id}")
    for child in list(edge):
        if local(child) in ("sourceAnchor", "targetAnchor"):
            edge.remove(child)
        elif local(child) == "bendpoints":
            child.set("points", "[0, 0, 0, 0]$[0, 0, 0, 0]")
    regenerate_ids(edge)
    return edge


def prepare_use_case_notation(model: ET.Element) -> None:
    notation_sample = ET.parse(papyrus_newchild_notation()).getroot()
    source_diagram = next(
        node
        for node in notation_sample.iter()
        if local(node) == "Diagram" and node.get("name") == "UseCaseDiagram"
    )
    subject_template = next(
        node
        for node in source_diagram
        if local(node) == "children" and node.get("type") == "Classifier_SubjectShape"
    )
    actor_template = next(
        node
        for node in source_diagram
        if local(node) == "children" and node.get("type") == "Actor_Shape"
    )
    association_template = next(
        node
        for node in source_diagram
        if local(node) == "edges" and node.get("type") == "Association_Edge"
    )
    include_template = next(
        node for node in source_diagram
        if local(node) == "edges" and node.get("type") == "Include_Edge"
    )

    subject = copy.deepcopy(subject_template)
    sample_views = [
        child for child in subject.iter()
        if local(child) == "children" and child.get("type") == "UseCase_Shape_CCN"
    ]
    if len(sample_views) != 7:
        raise RuntimeError(f"Papyrus sample has {len(sample_views)} use-case node views; expected seven")
    view_container = next(
        parent for parent in subject.iter()
        if any(child is sample_views[0] for child in parent)
    )
    for node in sample_views:
        view_container.remove(node)
    for index, (case_id, _) in enumerate(USE_CASES):
        node = copy.deepcopy(sample_views[index % len(sample_views)])
        set_semantic(node, "uml:UseCase", f"use_case_diagram.uml#{case_id}")
        set_layout(node, 55 + (index % 3) * 450, 55 + (index // 3) * 185, 365, 100)
        node.set("fontHeight", "16")
        view_container.append(node)
    set_semantic(subject, "uml:Component", "use_case_diagram.uml#component_traceability_system")
    set_layout(subject, 285, 35, 1410, 1030)
    regenerate_ids(subject)
    # Regenerating the group changes all inner view IDs. Capture them again by semantic href.
    usecase_views = {
        semantic_element(node).get("href", "").rsplit("#", 1)[-1]: id_of(node)
        for node in subject.iter()
        if local(node) == "children" and node.get("type") == "UseCase_Shape_CCN"
    }

    actors = {}
    for actor_id, x, y in (
        ("actor_systems_engineer", 40, 105),
        ("actor_requirements_engineer", 40, 435),
        ("actor_developer", 40, 765),
        ("actor_tester", 1780, 105),
        ("actor_project_manager", 1780, 435),
        ("actor_quality_auditor", 1780, 765),
    ):
        actor = copy.deepcopy(actor_template)
        set_semantic(actor, "uml:Actor", f"use_case_diagram.uml#{actor_id}")
        set_layout(actor, x, y, 130, 155)
        actor.set("fontHeight", "15")
        name_label = next(
            child for child in actor
            if local(child) == "children" and child.get("type") == "Actor_NameLabel"
        )
        label_layout = next(child for child in name_label if local(child) == "layoutConstraint")
        label_layout.set("x", "0")
        label_layout.set("y", "145")
        regenerate_ids(actor)
        actors[actor_id] = actor

    diagram = copy.deepcopy(source_diagram)
    for child in list(diagram):
        if local(child) in ("children", "edges"):
            diagram.remove(child)
        elif local(child) == "element":
            child.set("href", "use_case_diagram.uml#model_use_case")
    diagram.set("name", "Traceability System Use Case Diagram")
    set_id(diagram)
    diagram.append(subject)
    for actor in actors.values():
        diagram.append(actor)
    for index, (actor_id, semantic_id) in enumerate(USE_CASE_ASSOCIATIONS, 1):
        diagram.append(
            update_association_edge(
                association_template,
                id_of(actors[actor_id]),
                usecase_views[semantic_id],
                f"assoc_actor_case_{index}",
            )
        )
    for index, (base_id, addition_id) in enumerate(USE_CASE_INCLUDES, 1):
        edge = copy.deepcopy(include_template)
        edge.set("source", usecase_views[base_id])
        edge.set("target", usecase_views[addition_id])
        edge.set("lineColor", "2058871")  # stronger blue for directed include arrows
        set_semantic(edge, "uml:Include", f"use_case_diagram.uml#include_{index}")
        for child in list(edge):
            if local(child) in ("sourceAnchor", "targetAnchor"):
                edge.remove(child)
            elif local(child) == "bendpoints":
                child.set("points", "[0, 0, 0, 0]$[0, 0, 0, 0]")
        regenerate_ids(edge)
        diagram.append(edge)
    root = ET.Element(Q(XMI, "XMI"), {Q(XMI, "version"): "2.0"})
    root.append(diagram)
    write_native_resources(root, "use_case_diagram", id_of(diagram))


def write_native_resources(root: ET.Element, name: str, diagram_id: str) -> None:
    notation_path = OUT / f"{name}.notation"
    # xmi:type values contain QName text (for example notation:Shape), so their
    # prefixes must be declared even though ElementTree cannot infer them.
    root.set("xmlns:uml", UML)
    root.set("xmlns:ecore", ECORE)
    root.set("xmlns:style", USE_CASE_STYLE if name == "use_case_diagram" else CLASS_STYLE)
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(notation_path, encoding="utf-8", xml_declaration=True)
    di = ET.Element(
        Q(ARCH, "ArchitectureDescription"),
        {
            Q(XMI, "version"): "2.0",
            "contextId": "org.eclipse.papyrus.infra.services.edit.TypeContext",
        },
    )
    di_path = OUT / f"{name}.di"
    ET.ElementTree(di).write(di_path, encoding="utf-8", xml_declaration=True)
    # Keep a machine-readable index to distinguish native diagram resources from previews.
    manifest = {
        "application": "Eclipse Papyrus Desktop 2025-06 (7.1.0)",
        "semantic_model": f"{name}.uml",
        "native_diagram_resource": f"{name}.notation",
        "papyrus_di_resource": f"{name}.di",
        "diagram_id": diagram_id,
        "diagram_kind": "PapyrusUMLClassDiagram" if name == "class_diagram" else "UseCase",
        "diagram_image_renderer": "Eclipse Papyrus Desktop ExportAllDiagramsEngine via GMF CopyToImageUtil",
        "quick_review_image_renderer": "PlantUML preview; not used to create the native notation resource",
        "quick_review_preview": f"../diagrams/{name}.png",
        "papyrus_png_export": f"../diagrams/{name}_papyrus.png",
        "editable_in_papyrus": True,
    }
    (OUT / f"{name}_native_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    class_model, relationships = prepare_class_model()
    prepare_class_notation(class_model, relationships)
    usecase_model = update_use_case_model()
    prepare_use_case_notation(usecase_model)
    # Basic XMI and diagram-link checks before the resources are handed to Papyrus.
    for name in ("class_diagram", "use_case_diagram"):
        ET.parse(OUT / f"{name}.uml")
        notation = ET.parse(OUT / f"{name}.notation").getroot()
        diagram = next(item for item in notation.iter() if local(item) == "Diagram")
        nodes = [item for item in diagram if local(item) == "children"]
        edges = [item for item in diagram if local(item) == "edges"]
        for node in nodes:
            link = semantic_element(node).get("href", "")
            if not link.startswith(f"{name}.uml#"):
                raise RuntimeError(f"Invalid semantic link in {name}.notation: {link}")
        print(f"{name}: {len(nodes)} root nodes, {len(edges)} relationships; Papyrus notation written")


if __name__ == "__main__":
    main()
