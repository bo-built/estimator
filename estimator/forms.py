from django import forms


class XModelForm(forms.Form):
    def __init__(self, x_model, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.x_model = x_model
        for key, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            field.widget.attrs['autocomplete'] = 'off'
            self.fields[key].widget.attrs['x-model'] = f'{self.x_model}.{key}'


class ProjectInitForm(XModelForm):

    project_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter project name',
        })
    )

    description = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={
            'placeholder': 'Enter project description',
            'rows': 3,
        })
    )


class ProjectEditForm(ProjectInitForm):

    invoiced_charge = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter final invoiced amount',
        })
    )


class EstimateItemForm(forms.Form):
    def __init__(self, x_model, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.x_model = x_model
        self.template_name_table = 'forms/form_row_inputs.html'
        calculable_fields = [
            'estimated_quantity',
            'cost_rate',
            'charge_multiplier',
            'actual_quantity',
        ]

        for key, field in self.fields.items():
            field.widget.attrs['autocomplete'] = 'off'
            field.widget.attrs['style'] = 'width: 70px!important;'
            self.fields[key].widget.attrs['x-model'] = f'{self.x_model}.{key}'

        for field in calculable_fields:
            self.fields[field].widget.attrs['@input'] = (
                f'$nextTick(() => updateItemCharges({self.x_model}))'
            )

    estimated_quantity = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter estimated quantity',
            'step': .25,
            'required': True,
        })
    )

    cost_rate = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter cost rate',
            'step': .25,
            'required': True,
        })
    )

    charge_multiplier = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter charge multiplier',
            'step': .25,
            'required': True,
        })
    )

    estimated_cost = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter estimated cost',
            'disabled': True,
        })
    )

    estimated_profit = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter estimated profit',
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
            'step': .25,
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


class OneOffItemForm(XModelForm):
    name = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter item name',
            'required': True,
        })
    )
    estimated_quantity = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter estimated quantity',
            'step': .25,
            'min': 0,
            'required': True,
        })
    )

    cost_rate = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter cost rate',
            'step': .25,
            'min': 0,
            'required': True,
        })
    )

    charge_multiplier = forms.DecimalField(
        widget=forms.NumberInput(attrs={
            'placeholder': 'Enter charge multiplier',
            'step': .25,
            'min': 0,
            'required': True,
        })
    )
