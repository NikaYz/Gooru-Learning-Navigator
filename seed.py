# seed.py
from app import create_app, db
from app.models import User, Topic, Prerequisite, LearnerProficiency, Activity

app = create_app()

def seed_data():
    with app.app_context():
        print("Re-initializing Database...")
        db.drop_all()
        db.create_all()

        learner = User(username="student_01", role="learner")
        learner.set_password("password123")
        db.session.add(learner)
        db.session.commit()
        print(f"Created Learner with ID: {learner.id}")

        learner2 = User(username="student_02", role="learner")
        learner2.set_password("password123")
        db.session.add(learner2)
        db.session.commit()
        print(f"Created Learner with ID: {learner2.id}")

        teacher = User(username="teacher_01", role="teacher")
        teacher.set_password("password123")
        db.session.add(teacher)
        db.session.commit()
        print(f"Created Teacher with ID: {teacher.id}")

        t1 = Topic(id="T1", name="Linear Algebra")
        t2 = Topic(id="T2", name="Probability")
        t3 = Topic(id="T3", name="Neural Networks")
        db.session.add_all([t1, t2, t3])
        db.session.commit()
        print("Topics created.")

        t4 = Topic(id="T4", name="Python Basics")
        db.session.add(t4)
        db.session.commit()
        print("Topic of Python created.")

        p1 = Prerequisite(from_topic_id="T1", to_topic_id="T2")
        p2 = Prerequisite(from_topic_id="T2", to_topic_id="T3")
        db.session.add_all([p1, p2])

        prof1 = LearnerProficiency(learner_id=learner.id, topic_id="T1", score=0.85)
        prof2 = LearnerProficiency(learner_id=learner.id, topic_id="T2", score=0.40)
        db.session.add_all([prof1, prof2])

        acts = [
            Activity(learner_id=learner.id, topic_id="T1", activity_type="reading"),
            Activity(learner_id=learner.id, topic_id="T1", activity_type="coding"),
            Activity(learner_id=learner.id, topic_id="T2", activity_type="quiz")
        ]
        acts.extend([
            Activity(learner_id=learner.id, topic_id="T1", activity_type="discussion"),
            Activity(learner_id=learner.id, topic_id="T2", activity_type="reading"),
            Activity(learner_id=learner.id, topic_id="T2", activity_type="reading"),
        ])

        db.session.add_all(acts)
        db.session.commit()
        print("Data successfully persisted!")

if __name__ == "__main__":
    seed_data()