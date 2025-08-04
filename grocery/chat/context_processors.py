from chat.utils import get_unread_message_count

def unread_message_count(request):
    if request.user.is_authenticated:
        return {'unread_count': get_unread_message_count(request.user)}
    return {}