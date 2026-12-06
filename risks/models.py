from django.db import models
from django.conf import settings

# Create your models here.
class Tenant(models.Model):
    name = models.CharField(max_length=225)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
class Department(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=255)
    parent = models.ForeignKey(
        "self",
        on_delete = models.SET_NULL,
        null = True,
        blank = True,
        related_name = "children"
    )
    
    def __str__(self):
        return self.name

class RiskCategory(models.Model):
    name = models.CharField(max_length = 255)
    description = models.TextField(blank = True)
    
    def __str__(self):
        return self.name
    
class Control(models.Model):
    name = models.CharField(max_length = 255)
    description = models.TextField(blank = True)
    
    def __str__(self):
        return self.name
    
class Process(models.Model):
    name = models.CharField(max_length = 255)
    description = models.TextField(blank =  True)
    
    def __str__(self):
        return self.name

class Risk(models.Model):
    title = models.CharField(max_length = 255)
    description = models.TextField(blank = True)
    category = models.ForeignKey(RiskCategory, 
                                on_delete=models.PROTECT,
                                related_name="risks")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,
                            on_delete=models.PROTECT,
                            related_name="owned_risks")
    department = models.ForeignKey(Department,
                                on_delete=models.PROTECT,
                                related_name="department_risks")
    status = models.CharField(max_length = 50, choices=[
        ("open", "Open"),
        ("in_progress", "In Progress"),
        ("resolved", "Resolved")
    ], default="open")
    likelihood = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)], default=3)
    impact = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)], default=3)
    inherent_score = models.PositiveIntegerField(blank=True, null=True)
    residual_score = models.PositiveIntegerField(blank=True, null=True)
    controls = models.ManyToManyField(Control, related_name="risks", blank=True)
    processes = models.ManyToManyField(Process, related_name="risks", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
    
class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name = "profile")
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="user_profiles")
    
    def __str__(self):
        return f"{self.user.username} - {self.tenant.name}"