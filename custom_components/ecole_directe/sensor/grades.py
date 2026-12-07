"""Grades sensor for ecole_directe."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.components.sensor import (
    SensorEntityDescription,
)

from custom_components.ecole_directe.sensor.generic import EDGenericSensor

if TYPE_CHECKING:
    from custom_components.ecole_directe.api.client import EDEleve
    from custom_components.ecole_directe.coordinator import EDDataUpdateCoordinator

ENTITY_DESCRIPTIONS = (
    SensorEntityDescription(
        key="grades",
        translation_key="grades",
        icon="mdi:ab-testing",
        has_entity_name=True,
    ),
)


# Fields a grade carries in the coordinator data but not in the sensor
# attributes. A grade's programme elements (competences) are already exposed
# by the evaluations sensor; repeated here they doubled the attributes (29 KB
# for 48 grades), sent to every frontend on each change.
GRADE_FIELDS_NOT_EXPOSED = frozenset({"elements_programme"})


class EDGradesSensor(EDGenericSensor):
    """Representation of a ED sensor."""

    # The grade list outgrows the recorder's 16 KB attribute limit (HA logs
    # "exceed maximum size ... will not be stored"): it is not recorded, the
    # state (the grade count) still is.
    _unrecorded_attributes = frozenset({"notes"})

    def __init__(
        self,
        coordinator: EDDataUpdateCoordinator,
        entity_description: SensorEntityDescription,
        eleve: EDEleve,
    ) -> None:
        """Initialize the ED sensor."""
        super().__init__(
            coordinator,
            entity_description,
            f"{eleve.get_fullname_lower()}_notes",
            "Notes",
            eleve,
            "len",
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the state attributes."""
        attributes = []
        if self._child_info is None:
            return {}
        if self._key in self.coordinator.data:
            grades = self.coordinator.data[self._key]
            for grade in grades:
                attributes.append(
                    {
                        k: v
                        for k, v in grade.items()
                        if k not in GRADE_FIELDS_NOT_EXPOSED
                    }
                )
        result = super().extra_state_attributes
        result.update({"notes": attributes})
        return result
