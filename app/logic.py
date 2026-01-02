# app/logic.py
from collections import defaultdict

def calculate_recommendations(learner_id, topics, proficiencies, edges):
    scores = {t.id: 0.0 for t in topics}
    for p in proficiencies:
        scores[p.topic_id] = p.score

    prereq_graph = defaultdict(list)
    for edge in edges:
        prereq_graph[edge.to_topic_id].append(edge.from_topic_id)

    recommendations = []
    
    for topic in topics:
        current_score = scores.get(topic.id, 0.0)

        if current_score >= 0.7:
            continue

        prereqs = prereq_graph.get(topic.id, [])

        if not prereqs and current_score < 0.1:
            recommendations.append({
                "topic": topic.name,
                "reason": "This is a great foundational topic to start your journey."
            })
            continue

        mastered_all_prereqs = True
        missing_prereqs = []

        for p_id in prereqs:
            if scores.get(p_id, 0.0) < 0.7:
                mastered_all_prereqs = False
                p_name = next((t.name for t in topics if t.id == p_id), p_id)
                missing_prereqs.append(p_name)

        if mastered_all_prereqs and prereqs:
            recommendations.append({
                "topic": topic.name,
                "reason": f"You've cleared all prerequisites ({', '.join(missing_prereqs) if not missing_prereqs else 'Foundational concepts'}). Ready to advance!"
            })
            
    return recommendations 
