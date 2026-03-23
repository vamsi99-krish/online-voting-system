from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Candidate, Vote
import base64

@login_required
def index(request):
    candidates = Candidate.objects.all()
    has_voted = request.user.has_voted
    has_face_photo = bool(request.user.face_photo)
    return render(request, 'voting/index.html', {
        'candidates': candidates,
        'has_voted': has_voted,
        'has_face_photo': has_face_photo,
    })

@login_required
def vote(request, candidate_id):
    if request.method == 'POST':
        if request.user.has_voted:
            messages.error(request, 'You have already voted.')
            return redirect('index')
        
        candidate = get_object_or_404(Candidate, id=candidate_id)
        
        # Face verification
        face_photo_data = request.POST.get('face_photo_data', '')
        if not face_photo_data and not request.user.face_photo:
            # No face photo on file, allow voting without verification
            pass
        elif request.user.face_photo:
            if not face_photo_data:
                messages.error(request, 'Face verification is required to cast your vote. Please capture your face.')
                return redirect('index')
            
            try:
                from users.face_utils import compare_faces, detect_face
                
                # Decode the verification image
                if ',' in face_photo_data:
                    raw_data = face_photo_data.split(',')[1]
                else:
                    raw_data = face_photo_data
                ver_image_bytes = base64.b64decode(raw_data)
                
                if not detect_face(ver_image_bytes):
                    messages.error(request, 'No face detected. Please face the camera clearly and try again.')
                    return redirect('index')
                
                # Compare faces
                registered_path = request.user.face_photo.path
                is_match, similarity = compare_faces(registered_path, ver_image_bytes)
                
                if not is_match:
                    messages.error(request, f'Face verification failed. Your face does not match the registered photo. (Similarity: {similarity})')
                    return redirect('index')
                    
            except Exception as e:
                messages.error(request, f'Face verification error: {str(e)}. Please try again.')
                return redirect('index')
        
        # Get the video file from the request (legacy support)
        video_file = request.FILES.get('video')
        
        vote_record = Vote.objects.create(voter=request.user, candidate=candidate)
        if video_file:
            vote_record.video = video_file
            vote_record.save()
        
        request.user.has_voted = True
        request.user.save()
        
        messages.success(request, f'You successfully voted for {candidate.name}! Face verified ✓')
        return redirect('index')
    return redirect('index')
