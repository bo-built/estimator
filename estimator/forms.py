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


class EstimateItemForm(forms.Form):
    def __init__(self, x_model, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.x_model = x_model
        self.template_name_table = 'forms/form_row_inputs.html'
        for key, field in self.fields.items():
            field.widget.attrs['autocomplete'] = 'off'
            field.widget.attrs['style'] = 'width: 70px!important;'
            self.fields[key].widget.attrs['x-model'] = f'{self.x_model}.{key}'

    estimated_quantity = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter estimated quantity',
            'required': True,
        })
    )

    cost_rate = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter cost rate',
            'required': True,
        })
    )

    charge_multiplier = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter charge multiplier',
            'required': True,
        })
    )

    estimated_cost = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter estimated cost',
            'disabled': True,
        })
    )

    estimated_charge = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter estimated charge',
            'disabled': True,
        })
    )

    actual_quantity = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter actual quantity',
            'required': False,
        })
    )

    realized_cost = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter realized cost',
            'disabled': True,
        })
    )

    realized_profit = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter realized profit',
            'disabled': True,
        })
    )
