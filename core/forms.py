from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Subject, StudySession, Mark

class Register(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")

class OwnedForm(forms.ModelForm):
    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        if "subject" in self.fields:
            self.fields["subject"].queryset = Subject.objects.filter(user=user)

def make(model_, names, widgets=None):
    meta = type("Meta", (), {"model": model_, "fields": names, "widgets": widgets or {}})
    return type(model_.__name__ + "Form", (OwnedForm,), {"Meta": meta})

date = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
FORMS = {
    "subject": make(Subject, ["name"]),
    "session": make(StudySession, ["subject", "title", "date", "start_time", "duration", "notes"],
        {"date": date, "start_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
         "notes": forms.Textarea(attrs={"rows": 3})}),
    "mark": make(Mark, ["subject", "exam_name", "obtained", "total", "date"], {"date": date}),
}
