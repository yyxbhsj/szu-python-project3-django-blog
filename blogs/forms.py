from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import BlogPost


class PostForm(forms.ModelForm):
    """Shared presentation for the two independent post forms."""

    class Meta:
        model = BlogPost
        fields = ("title", "text")
        labels = {"title": "Title", "text": "Dispatch"}
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "field-input",
                    "placeholder": "Give this dispatch a headline",
                    "autocomplete": "off",
                    "maxlength": 200,
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "class": "field-input field-textarea",
                    "placeholder": "Start writing here…",
                    "rows": 12,
                }
            ),
        }
        help_texts = {
            "title": "A short, memorable name for your transmission.",
            "text": "Plain text is perfect. Blank lines become paragraphs.",
        }
        error_messages = {
            "title": {
                "required": "Every dispatch needs a title.",
            },
            "text": {
                "required": "The page is still empty — write a line or two.",
            },
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Every dispatch needs a title.")
        return title

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if not text:
            raise forms.ValidationError("The page is still empty — write a line or two.")
        return text


class NewPostForm(PostForm):
    """The New post form: title and text only. Owner is set in the view."""


class EditPostForm(PostForm):
    """The Edit post form: loads an existing post and updates it in place."""


class OrbitAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Username"
        self.fields["username"].widget.attrs.update(
            {
                "class": "field-input",
                "placeholder": "Your call sign",
                "autocomplete": "username",
                "autofocus": True,
            }
        )
        self.fields["password"].label = "Password"
        self.fields["password"].widget.attrs.update(
            {
                "class": "field-input",
                "placeholder": "Your secret phrase",
                "autocomplete": "current-password",
            }
        )


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserCreationForm.Meta.model
        fields = ("username", "first_name", "last_name")
        labels = {
            "username": "Username",
            "first_name": "First name",
            "last_name": "Last name",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = "Letters, digits and @/./+/-/_ only."
        self.fields["first_name"].help_text = "Shown as the author name on your posts."
        widgets = {
            "username": ("field-input", "Pick a handle for the log", "username"),
            "first_name": ("field-input", "p1nutter", "given-name"),
            "last_name": ("field-input", "Your last name", "family-name"),
            "password1": ("field-input", "At least 8 characters", "new-password"),
            "password2": ("field-input", "Repeat your password", "new-password"),
        }
        for name, (css, hint, autocomplete) in widgets.items():
            field = self.fields[name]
            field.widget.attrs.update(
                {"class": css, "placeholder": hint, "autocomplete": autocomplete}
            )
        self.order_fields(
            ["username", "first_name", "last_name", "password1", "password2"]
        )
