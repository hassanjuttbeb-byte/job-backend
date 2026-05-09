"""LangGraph planner agent for generating targeted job search queries."""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class PlannerState(TypedDict):
    cv_skills: list[str]
    generated_queries: list[str]


def _plan_queries(state: PlannerState) -> PlannerState:
    """
    Build initial job search queries from extracted CV skills.

    TODO: Replace simple templating with LLM-based query planning.
    """
    skills = state.get("cv_skills", [])
    queries = [f"{skill} jobs remote" for skill in skills if skill.strip()]
    return {"cv_skills": skills, "generated_queries": queries}


def build_planner_graph():
    """Construct and compile planner graph."""
    graph = StateGraph(PlannerState)
    graph.add_node("plan_queries", _plan_queries)
    graph.add_edge(START, "plan_queries")
    graph.add_edge("plan_queries", END)
    return graph.compile()


def generate_search_queries(cv_skills: list[str]) -> list[str]:
    """Public helper to generate job search queries from CV skills."""
    planner = build_planner_graph()
    result = planner.invoke({"cv_skills": cv_skills, "generated_queries": []})
    return result.get("generated_queries", [])
