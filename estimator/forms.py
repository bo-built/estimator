from django import forms


class ProjectForm(forms.Form):
    def __init__(self, x_model, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.x_model = x_model
        for key, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['autocomplete'] = 'off'
            field.widget.attrs['required'] = True
            self.fields[key].widget.attrs['x-model'] = f'{self.x_model}.{key}'

    project_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter project name',
        })
    )

    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Enter project description',
            'rows': 3,
        })
    )
