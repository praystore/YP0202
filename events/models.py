from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator, EmailValidator


class Speaker(models.Model):
    """Спикер"""
    name = models.CharField('Имя', max_length=100)
    email = models.EmailField('Email', unique=True)
    bio = models.TextField('Биография', blank=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)

    class Meta:
        verbose_name = 'Спикер'
        verbose_name_plural = 'Спикеры'

    def __str__(self):
        return self.name


class Event(models.Model):
    """Мероприятие"""
    STATUS_CHOICES = [
        ('planned', 'Запланировано'),
        ('ongoing', 'В процессе'),
        ('completed', 'Завершено'),
        ('cancelled', 'Отменено'),
    ]

    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    date = models.DateTimeField('Дата и время')
    location = models.CharField('Место проведения', max_length=300)
    max_participants = models.IntegerField('Максимум участников', default=50)
    current_participants = models.IntegerField('Текущее количество участников', default=0)
    price = models.DecimalField('Стоимость', max_digits=10, decimal_places=2, default=0)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='planned')
    speakers = models.ManyToManyField(Speaker, verbose_name='Спикеры', blank=True)
    image = models.ImageField('Изображение', upload_to='events/', blank=True, null=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Мероприятие'
        verbose_name_plural = 'Мероприятия'
        ordering = ['date']

    def __str__(self):
        return self.title

    def is_available(self):
        return self.current_participants < self.max_participants

    def places_left(self):
        return self.max_participants - self.current_participants


class Participant(models.Model):
    """Участник"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    phone = models.CharField('Телефон', max_length=20)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    city = models.CharField('Город', max_length=100, blank=True)

    class Meta:
        verbose_name = 'Участник'
        verbose_name_plural = 'Участники'

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Registration(models.Model):
    """Регистрация на мероприятие"""
    STATUS_CHOICES = [
        ('registered', 'Зарегистрирован'),
        ('confirmed', 'Подтвержден'),
        ('cancelled', 'Отменен'),
        ('attended', 'Посетил'),
    ]

    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, verbose_name='Участник')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, verbose_name='Мероприятие')
    registration_date = models.DateTimeField('Дата регистрации', auto_now_add=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='registered')

    class Meta:
        verbose_name = 'Регистрация'
        verbose_name_plural = 'Регистрации'
        unique_together = ['participant', 'event']

    def __str__(self):
        return f"{self.participant} - {self.event}"


class Schedule(models.Model):
    """Расписание (для детального расписания в рамках мероприятия)"""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='schedules', verbose_name='Мероприятие')
    start_time = models.DateTimeField('Время начала')
    end_time = models.DateTimeField('Время окончания')
    title = models.CharField('Название сессии', max_length=200)
    description = models.TextField('Описание', blank=True)
    speaker = models.ForeignKey(Speaker, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Спикер')
    location = models.CharField('Место', max_length=200, blank=True)

    class Meta:
        verbose_name = 'Расписание'
        verbose_name_plural = 'Расписания'
        ordering = ['start_time']

    def __str__(self):
        return f"{self.event.title} - {self.title}"