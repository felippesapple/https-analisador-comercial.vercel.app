"""
Goal Allocation Service
Implements various algorithms for distributing goals across entities
"""

from typing import List, Dict, Any
import pandas as pd
import numpy as np
from ..models.goal import Goal, GoalAllocation, AllocationMethod, AllocationRequest


class GoalAllocationService:
    """Service for allocating goals to entities using different methods"""

    @staticmethod
    def allocate_equal(goal: Goal, entities: List[Dict[str, Any]]) -> List[GoalAllocation]:
        """
        Allocate goal equally among entities

        Args:
            goal: Goal to allocate
            entities: List of entities to allocate to

        Returns:
            List of goal allocations
        """
        if not entities:
            raise ValueError("Entities list cannot be empty")

        allocated_value = goal.target_value / len(entities)
        allocations = []

        for entity in entities:
            allocation = GoalAllocation(
                goal_id=goal.id or 0,
                entity_id=entity.get('id'),
                entity_name=entity.get('name'),
                allocated_value=allocated_value,
                weight=1.0 / len(entities),
                allocation_method=AllocationMethod.EQUAL
            )
            allocations.append(allocation)

        return allocations

    @staticmethod
    def allocate_proportional(goal: Goal, entities: List[Dict[str, Any]],
                             capacity_key: str = 'capacity') -> List[GoalAllocation]:
        """
        Allocate goal proportionally based on entity capacity

        Args:
            goal: Goal to allocate
            entities: List of entities with capacity values
            capacity_key: Key for capacity value in entity dict

        Returns:
            List of goal allocations
        """
        if not entities:
            raise ValueError("Entities list cannot be empty")

        total_capacity = sum(entity.get(capacity_key, 1.0) for entity in entities)

        if total_capacity == 0:
            raise ValueError("Total capacity cannot be zero")

        allocations = []

        for entity in entities:
            capacity = entity.get(capacity_key, 1.0)
            proportion = capacity / total_capacity
            allocated_value = goal.target_value * proportion

            allocation = GoalAllocation(
                goal_id=goal.id or 0,
                entity_id=entity.get('id'),
                entity_name=entity.get('name'),
                allocated_value=allocated_value,
                weight=proportion,
                allocation_method=AllocationMethod.PROPORTIONAL,
                metadata={'capacity': capacity}
            )
            allocations.append(allocation)

        return allocations

    @staticmethod
    def allocate_weighted(goal: Goal, entities: List[Dict[str, Any]]) -> List[GoalAllocation]:
        """
        Allocate goal based on custom weights

        Args:
            goal: Goal to allocate
            entities: List of entities with weight values

        Returns:
            List of goal allocations
        """
        if not entities:
            raise ValueError("Entities list cannot be empty")

        total_weight = sum(entity.get('weight', 1.0) for entity in entities)

        if total_weight == 0:
            raise ValueError("Total weight cannot be zero")

        allocations = []

        for entity in entities:
            weight = entity.get('weight', 1.0)
            normalized_weight = weight / total_weight
            allocated_value = goal.target_value * normalized_weight

            allocation = GoalAllocation(
                goal_id=goal.id or 0,
                entity_id=entity.get('id'),
                entity_name=entity.get('name'),
                allocated_value=allocated_value,
                weight=normalized_weight,
                allocation_method=AllocationMethod.WEIGHTED
            )
            allocations.append(allocation)

        return allocations

    @staticmethod
    def allocate_custom(goal: Goal, entities: List[Dict[str, Any]],
                       allocations_map: Dict[int, float]) -> List[GoalAllocation]:
        """
        Allocate goal with custom predefined values

        Args:
            goal: Goal to allocate
            entities: List of entities
            allocations_map: Map of entity_id to allocated value

        Returns:
            List of goal allocations
        """
        if not entities:
            raise ValueError("Entities list cannot be empty")

        allocations = []
        total_allocated = sum(allocations_map.values())

        for entity in entities:
            entity_id = entity.get('id')
            allocated_value = allocations_map.get(entity_id, 0)
            weight = allocated_value / total_allocated if total_allocated > 0 else 0

            allocation = GoalAllocation(
                goal_id=goal.id or 0,
                entity_id=entity_id,
                entity_name=entity.get('name'),
                allocated_value=allocated_value,
                weight=weight,
                allocation_method=AllocationMethod.CUSTOM
            )
            allocations.append(allocation)

        return allocations

    @staticmethod
    def calculate_allocation_summary(allocations: List[GoalAllocation],
                                    goal: Goal) -> Dict[str, Any]:
        """
        Calculate summary statistics for allocations

        Args:
            allocations: List of allocations
            goal: Original goal

        Returns:
            Summary dictionary
        """
        df = pd.DataFrame([a.model_dump() for a in allocations])

        total_allocated = df['allocated_value'].sum()
        allocation_percentage = (total_allocated / goal.target_value * 100) if goal.target_value > 0 else 0

        summary = {
            'total_allocated': total_allocated,
            'target_value': goal.target_value,
            'allocation_percentage': allocation_percentage,
            'variance': total_allocated - goal.target_value,
            'variance_percentage': ((total_allocated - goal.target_value) / goal.target_value * 100) if goal.target_value > 0 else 0,
            'number_of_entities': len(allocations),
            'average_allocation': df['allocated_value'].mean(),
            'min_allocation': df['allocated_value'].min(),
            'max_allocation': df['allocated_value'].max(),
            'std_deviation': df['allocated_value'].std(),
            'allocation_method': allocations[0].allocation_method if allocations else None
        }

        return summary

    def allocate(self, request: AllocationRequest, goal: Goal) -> Dict[str, Any]:
        """
        Main allocation method that dispatches to specific allocation strategies

        Args:
            request: Allocation request with entities and method
            goal: Goal to allocate

        Returns:
            Dictionary with allocations and summary
        """
        if request.method == AllocationMethod.EQUAL:
            allocations = self.allocate_equal(goal, request.entities)
        elif request.method == AllocationMethod.PROPORTIONAL:
            allocations = self.allocate_proportional(goal, request.entities)
        elif request.method == AllocationMethod.WEIGHTED:
            allocations = self.allocate_weighted(goal, request.entities)
        else:
            raise ValueError(f"Unsupported allocation method: {request.method}")

        summary = self.calculate_allocation_summary(allocations, goal)

        return {
            'goal': goal,
            'allocations': allocations,
            'summary': summary
        }
