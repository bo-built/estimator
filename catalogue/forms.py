from decimal import Decimal
from django import forms


class EstimableItemQuickForm(forms.Form):
    def __init__(self, x_model, user, catalogue, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.template_name_table = 'forms/form_row.html'
        self.x_model = x_model
        for key, field in self.fields.items():
            field.widget.attrs['autocomplete'] = 'off'
            self.fields[key].widget.attrs['x-model'] = f'{self.x_model}.{key}'
            self.fields[key].widget.attrs['class'] = 'form-control'
        self.fields['cost_rate'].widget.attrs['@input'] = (
            f'$nextTick(() => updateChargeRate({self.x_model}))'
        )

        self.fields['charge_multiplier'].widget.attrs['@input'] = (
            f'$nextTick(() => updateChargeRate({self.x_model}))'
        )

        self.fields['name'].widget.attrs[':class'] = (
            f"{{ 'is-invalid': nameIsDuplicate({self.x_model}) }}"
        )

        self.fields['code'].widget.attrs[':class'] = (
            f"{{ 'is-invalid': codeIsDuplicate({self.x_model}) }}"
        )

    name = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Item name...',
            'required': True,
            'style': 'width: 100%'
        })
    )

    code = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Item Code...',
            'required': True,
        })
    )

    cost_rate = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=Decimal('0.00'),
        max_value=Decimal('999999.99'),
        widget=forms.NumberInput(
            attrs={
                'step': '0.25',
                'placeholder': '0.00',
            }
        ),
    )

    charge_multiplier = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=Decimal('0.00'),
        max_value=Decimal('999999.99'),
        widget=forms.NumberInput(
            attrs={
                'step': '0.25',
                'placeholder': '0.00',
            }
        ),
    )

    charge_rate = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        min_value=Decimal('0.00'),
        max_value=Decimal('999999.99'),
        disabled=True,
        widget=forms.NumberInput(
            attrs={
                'step': '0.25',
                'placeholder': '0.00',
            }
        ),
    )
