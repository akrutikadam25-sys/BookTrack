from django import forms
from .models import Book

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "isbn", "copies"]

    def clean_copies(self):
        n = self.cleaned_data["copies"]
        out = self.instance.loan_set.filter(returned_at=None).count() if self.instance.pk else 0
        if n < out:
            raise forms.ValidationError(f"{out} copies are on loan right now.")
        return n
