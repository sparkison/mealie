import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String, Table, UniqueConstraint, orm
from sqlalchemy.ext.associationproxy import AssociationProxy, association_proxy
from sqlalchemy.orm import Mapped, mapped_column

from mealie.db.models.recipe.tag import Tag, plan_rules_to_tags

from .._model_base import BaseMixins, FilterableColumn, SqlAlchemyBase
from .._model_utils.auto_init import auto_init
from .._model_utils.guid import GUID
from ..recipe.category import Category, plan_rules_to_categories

if TYPE_CHECKING:
    from ..group import Group
    from ..recipe import RecipeModel
    from ..users import User
    from .household import Household


class GroupMealPlanNamedPlan(SqlAlchemyBase, BaseMixins):
    __tablename__ = "group_meal_plan_named_plans"

    id: FilterableColumn[GUID] = mapped_column(GUID, primary_key=True, default=GUID.generate)
    name: FilterableColumn[str] = mapped_column(String, nullable=False, index=True)
    group_id: FilterableColumn[GUID] = mapped_column(GUID, ForeignKey("groups.id"), nullable=False, index=True)
    entries: Mapped[list[GroupMealPlanNamedPlanEntry]] = orm.relationship(
        "GroupMealPlanNamedPlanEntry",
        back_populates="plan",
        cascade="all, delete-orphan",
        order_by="GroupMealPlanNamedPlanEntry.created_at",
    )

    @auto_init()
    def __init__(self, **_) -> None:
        pass


class GroupMealPlanNamedPlanEntry(SqlAlchemyBase, BaseMixins):
    __tablename__ = "group_meal_plan_named_plan_entries"

    id: Mapped[GUID] = mapped_column(GUID, primary_key=True, default=GUID.generate)
    plan_id: Mapped[GUID] = mapped_column(
        GUID, ForeignKey("group_meal_plan_named_plans.id"), nullable=False, index=True
    )
    recipe_id: Mapped[GUID | None] = mapped_column(GUID, ForeignKey("recipes.id"), nullable=True, index=True)
    entry_type: Mapped[str] = mapped_column(String, nullable=False, default="dinner")
    title: Mapped[str] = mapped_column(String, nullable=False, default="")
    text: Mapped[str] = mapped_column(String, nullable=False, default="")
    recipe_scale: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)

    plan: Mapped[GroupMealPlanNamedPlan] = orm.relationship("GroupMealPlanNamedPlan", back_populates="entries")
    recipe: Mapped[RecipeModel | None] = orm.relationship("RecipeModel", uselist=False)

    @auto_init()
    def __init__(self, **_) -> None:
        pass


plan_rules_to_households = Table(
    "plan_rules_to_households",
    SqlAlchemyBase.metadata,
    Column("group_plan_rule_id", GUID, ForeignKey("group_meal_plan_rules.id"), index=True),
    Column("household_id", GUID, ForeignKey("households.id"), index=True),
    UniqueConstraint("group_plan_rule_id", "household_id", name="group_plan_rule_id_household_id_key"),
)


class GroupMealPlanRules(BaseMixins, SqlAlchemyBase):
    __tablename__ = "group_meal_plan_rules"

    id: FilterableColumn[GUID] = mapped_column(GUID, primary_key=True, default=GUID.generate)
    group_id: FilterableColumn[GUID | None] = mapped_column(GUID, ForeignKey("groups.id"), nullable=False, index=True)
    household_id: FilterableColumn[GUID | None] = mapped_column(GUID, ForeignKey("households.id"), index=True)

    day: FilterableColumn[str] = mapped_column(
        String, nullable=False, default="unset"
    )  # "MONDAY", "TUESDAY", "WEDNESDAY", etc...
    entry_type: FilterableColumn[str] = mapped_column(
        String, nullable=False, default=""
    )  # "breakfast", "lunch", "dinner", etc ...
    query_filter_string: Mapped[str] = mapped_column(String, nullable=False, default="")

    # Old filters - deprecated in favor of query filter strings
    categories: Mapped[list[Category]] = orm.relationship(Category, secondary=plan_rules_to_categories)
    tags: Mapped[list[Tag]] = orm.relationship(Tag, secondary=plan_rules_to_tags)
    households: Mapped[list[Household]] = orm.relationship("Household", secondary=plan_rules_to_households)

    @auto_init()
    def __init__(self, **_) -> None:
        pass


class GroupMealPlan(SqlAlchemyBase, BaseMixins):
    __tablename__ = "group_meal_plans"

    date: FilterableColumn[datetime.date] = mapped_column(Date, index=True, nullable=False)
    end_date: FilterableColumn[datetime.date | None] = mapped_column(Date, index=True, nullable=True)
    position: FilterableColumn[int] = mapped_column(Integer, nullable=False, default=0)
    entry_type: FilterableColumn[str] = mapped_column(String, index=True, nullable=False)
    title: FilterableColumn[str] = mapped_column(String, index=True, nullable=False)
    text: FilterableColumn[str] = mapped_column(String, nullable=False)

    group_id: FilterableColumn[GUID | None] = mapped_column(GUID, ForeignKey("groups.id"), index=True)
    group: Mapped[Group | None] = orm.relationship("Group", back_populates="mealplans")
    household_id: AssociationProxy[GUID] = association_proxy("user", "household_id")
    household: AssociationProxy[Household] = association_proxy("user", "household")
    user_id: FilterableColumn[GUID | None] = mapped_column(GUID, ForeignKey("users.id"), index=True)
    user: Mapped[User | None] = orm.relationship("User", back_populates="mealplans")

    recipe_id: FilterableColumn[GUID | None] = mapped_column(GUID, ForeignKey("recipes.id"), index=True)
    recipe_scale: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    recipe: Mapped[RecipeModel | None] = orm.relationship("RecipeModel", back_populates="meal_entries", uselist=False)

    @auto_init()
    def __init__(self, **_) -> None:
        pass
