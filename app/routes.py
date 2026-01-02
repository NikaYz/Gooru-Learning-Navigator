# app/routes.py
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from sqlalchemy import func
from .models import db, User, Topic, Prerequisite, LearnerProficiency, Activity
from .logic import calculate_recommendations

api = Blueprint('api', __name__)

@api.route('/learner/<int:learner_id>/map', methods=['GET'])
@jwt_required()
def get_map(learner_id):
    claims = get_jwt()
    current_user_id = int(get_jwt_identity())
    if claims.get('role') == 'learner' and current_user_id != learner_id:
        return jsonify({"error": "Access Denied: You can only view your own navigator map."}), 403

    user = User.query.get(learner_id)
    if not user:
        return jsonify({"error": "Learner not found"}), 404

    topics = Topic.query.all()
    profs = LearnerProficiency.query.filter_by(learner_id=learner_id).all()
    edges = Prerequisite.query.all()

    scores = {p.topic_id: p.score for p in profs}

    return jsonify({
        "learner_name": user.username,
        "topics": [{"id": t.id, "name": t.name, "proficiency": scores.get(t.id, 0.0)} for t in topics],
        "edges": [{"from": e.from_topic_id, "to": e.to_topic_id} for e in edges]
    })

@api.route('/learner/<int:learner_id>/activities', methods=['GET'])
@jwt_required()
def get_activities(learner_id):
    claims = get_jwt()
    if claims['role'] == 'learner' and int(get_jwt_identity()) != learner_id:
        return jsonify({"error": "Unauthorized"}), 403

    results = db.session.query(
        Activity.activity_type, 
        func.count(Activity.id)
    ).filter(Activity.learner_id == learner_id).group_by(Activity.activity_type).all()

    activity_counts = {"reading": 0, "coding": 0, "discussion": 0, "quiz": 0}

    for act_type, count in results:
        key = str(act_type).lower()
        activity_counts[key] = count

    return jsonify({
        "learner_id": learner_id,
        "activities": activity_counts
    })

@api.route('/learner/<int:learner_id>/recommendations', methods=['GET'])
@jwt_required()
def get_recs(learner_id):
    claims = get_jwt()
    current_user_id = int(get_jwt_identity())

    if claims['role'] == 'learner' and current_user_id != learner_id:
        return jsonify({"error": "Unauthorized"}), 403
    topics = Topic.query.all()
    profs = LearnerProficiency.query.filter_by(learner_id=learner_id).all()
    edges = Prerequisite.query.all()
    
    recs = calculate_recommendations(learner_id, topics, profs, edges)
    return jsonify({"learner_id": learner_id, "recommendations": recs})

@api.route("/teacher/learner/<int:learner_id>/insights", methods=["GET"])
@jwt_required()
def learner_insights(learner_id):
    claims = get_jwt()
    if claims.get("role") != "teacher":
        return jsonify({"error": "Teacher access required"}), 403

    learner = User.query.get_or_404(learner_id)

    profs = (
        db.session.query(LearnerProficiency, Topic)
        .join(Topic, Topic.id == LearnerProficiency.topic_id)
        .filter(LearnerProficiency.learner_id == learner_id)
        .all()
    )

    if profs:
        avg_proficiency = round(
            sum(p.score for p, _ in profs) / len(profs), 2
        )
    else:
        avg_proficiency = 0.0

    weakest_topic = None
    if profs:
        weakest = min(profs, key=lambda x: x[0].score)
        weakest_topic = {
            "id": weakest[1].id,
            "name": weakest[1].name,
            "score": weakest[0].score
        }

    activity_counts = (
        db.session.query(
            Activity.activity_type,
            func.count(Activity.id)
        )
        .filter(Activity.learner_id == learner_id)
        .group_by(Activity.activity_type)
        .all()
    )

    total_activity_types = 4  # reading, coding, discussion, quiz
    used_types = len(activity_counts)

    dominant_activity = None
    if activity_counts:
        dominant_activity = max(activity_counts, key=lambda x: x[1])[0]

    diversity_score = round(used_types / total_activity_types, 2)

    activity_diversity = {
        "types_used": used_types,
        "dominant_activity": dominant_activity,
        "diversity_score": diversity_score
    }

    if avg_proficiency < 0.4:
        risk_level = "high"
    elif avg_proficiency < 0.7:
        risk_level = "medium"
    else:
        risk_level = "low"

    if weakest_topic:
        summary = (
            f"Learner shows {risk_level} risk and struggles most with "
            f"{weakest_topic['name']}."
        )
    else:
        summary = "Learner has not yet engaged with any topics."

    return jsonify({
        "learner_id": learner.id,
        "avg_proficiency": avg_proficiency,
        "weakest_topic": weakest_topic,
        "activity_diversity": activity_diversity,
        "risk_level": risk_level,
        "summary": summary
    }), 200
