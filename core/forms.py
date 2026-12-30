from django import forms
from .models import Profile, DistrictRequest, TravelPlan, CommunityPost, Endorsement


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['hometown', 'college', 'year', 'bio', 'profile_pic', 'id_document', 'college_id_document']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        hometown = cleaned_data.get('hometown')
        id_document = cleaned_data.get('id_document')
        college = cleaned_data.get('college')
        college_id_document = cleaned_data.get('college_id_document')
        
        from django.core.files.uploadedfile import UploadedFile
        
        if hometown:
            if not self.instance.is_aadhaar_verified and not id_document and not self.instance.id_document:
                self.add_error('id_document', 'You must verify via Aadhaar or upload an ID document to set a hometown.')
            
        if college:
            if not self.instance.is_college_verified:
                self.add_error('college', 'You must verify your College Email first.')
            if not college_id_document and not self.instance.college_id_document:
                self.add_error('college_id_document', 'Uploading a valid College ID document is also mandatory.')
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Reset verification if they change their hometown or college
        if instance.pk:
            try:
                old_instance = Profile.objects.get(pk=instance.pk)
                if old_instance.hometown != instance.hometown:
                    instance.is_hometown_verified = False
                if old_instance.college != instance.college:
                    instance.is_college_verified = False
            except Profile.DoesNotExist:
                pass
        
        if commit:
            instance.save()
                    
        return instance


class DistrictRequestForm(forms.ModelForm):
    class Meta:
        model = DistrictRequest
        fields = ['description']



class TravelPlanForm(forms.ModelForm):
    class Meta:
        model = TravelPlan
        fields = ['origin', 'destination', 'travel_date', 'capacity_kg', 'notes']
        widgets = {
            'travel_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

class CommunityPostForm(forms.ModelForm):
    class Meta:
        model = CommunityPost
        fields = ['post_type', 'is_urgent', 'title', 'content', 'event_date', 'travel_date']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
            'event_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'travel_date': forms.DateInput(attrs={'type': 'date'}),
        }

class EndorsementForm(forms.ModelForm):
    class Meta:
        model = Endorsement
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Write a short endorsement message...'}),
        }