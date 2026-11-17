# from celery import Celery
# from app import app

# def making_new_celery(flask_app):
#     celery = Celery(
#         flask_app.import_name,
#         broker="redis://localhost:6379/0",
#         backend="redis://localhost:6379/1"
#     )

#     celery.conf.update(
#         time_zone ="Asia/Kolkata",
#         enable_utc = True,
#         task_track_started=True
#     )

#     class ContextTask(celery.Task):
#         def __call__(self,*args,**kwargs):
#             with flask_app.app_context():
#                 return self.run(*args,**kwargs)
            
#     celery.Task = ContextTask
#     return celery
# celery = making_new_celery(app)
# celery.autodiscover_tasks(["tasks"])
# import tasks as tasks



from celery import Celery
from celery.schedules import crontab
from app import app


def making_new_celery(flask_app):

    celery = Celery(
        flask_app.import_name,
        broker="redis://localhost:6379/0",
        backend="redis://localhost:6379/1",
        include=["tasks"]
    )

    celery.conf.update(
        timezone="Asia/Kolkata",
        enable_utc=True,
        task_track_started=True,

        beat_schedule={
            "daily-examination-reminder": {
                "task": "tasks.send_daily_exam_reminders",
                "schedule": crontab(hour=9, minute=0)
            },

            "monthly-examination-report": {
                "task": "tasks.generate_monthly_exam_report",
                "schedule": crontab(
                    day_of_month=1,
                    hour=9,
                    minute=30
                )
            }
        }
    )

    class ContextTask(celery.Task):

        def __call__(self, *args, **kwargs):
            with flask_app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask

    return celery


celery = making_new_celery(app)
