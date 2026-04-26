from django.shortcuts import render, redirect
from django.http import JsonResponse
import json
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse
import hashlib              # for generating hash
from .models import Register,Landdetails,LandRequest,LandRegistration
from .forms import Land
import segno                # for generating qr code
import os
from .utils import Blockchain
from .ipfs_utils import upload_to_ipfs
from .ml_model import FraudDetector
from reportlab.pdfgen import canvas

import google.generativeai as genai
from dotenv import load_dotenv
import base64

load_dotenv()
try:
    genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
except Exception as e:
    print(f"Gemini AI not configured: {e}")

INDEX_PAGE = 'index.html'
LOGIN_PAGE = 'login.html'
REGISTER_PAGE = 'register.html'
SELLER_HOME_PAGE = 'sellerhome.html'
BUYER_HOME_PAGE = 'buyerhome.html'
VIEW_LAND_DETAILS = 'viewland.html'
REQUST_LAND_PAGE  = 'makerequest.html'
ADD_LAND_PAGE='addland.html'
VIEW_LAND_REQUSTS = 'viewrequest.html'
BUYER_LAND_REQUESTS = 'buyer_landrequests.html'
LAND_REGISTRATION = 'add_registration.html'
SELLER_LANDS = 'sellerlands.html'
BUYER_REGISTRATIONS = 'buyer_registrations.html'



def get_contract_config(req):
    address, abi = Blockchain.get_instance().get_contract_details()
    return JsonResponse({"address": address, "abi": abi})

def upload_ipfs_view(req):
    if req.method == 'POST' and req.FILES.get('photo'):
        ipfs_hash = upload_to_ipfs(req.FILES['photo'])
        return JsonResponse({'ipfs_hash': ipfs_hash})
    return JsonResponse({'error': 'No file uploaded'}, status=400)

def index(req):
    return render(req, INDEX_PAGE)


def login_user(req):
    if req.method == 'POST':
        username = req.POST['email']
        password = req.POST['password']
        utype = req.POST['utype']

        data = Register.objects.filter(email = username,password = password,usertype=utype).exists()
        
        if data:
            req.session['email']=username
            if utype=="Seller":
                return render(req,'sellerhome.html')
            else:
                return render(req,'buyerhome.html')
        else:
            messages.warning(req,"Details are not valid")
            return render(req,"login.html")

    return render(req, LOGIN_PAGE)


# DigiLocker Simulation View
def digilocker_login(req):
    return render(req, 'digilocker_login.html')

# method to register user
def register_user(req):
    if req.method == 'POST':
        username = req.POST['username']
        password = req.POST['password']
        pno = req.POST['pno']
        addr = req.POST['addr']
        utype = req.POST['utype']
        name = req.POST['name']
        c_password = req.POST['confirm_password']
        
        # DigiLocker Fields
        is_verified = req.POST.get('is_digilocker_verified') == 'true'
        aadhaar = req.POST.get('aadhaar_number', '')

        if not is_verified:
            messages.error(req, 'Please verify your identity with DigiLocker first.',
                           extra_tags='alert alert-warning')
            return render(req, REGISTER_PAGE)

        if password != c_password:
            messages.error(req, 'Password does not match',
                           extra_tags='alert alert-danger')
            return render(req, REGISTER_PAGE)
        if Register.objects.filter(email=username).exists():
            messages.error(req, 'Username already exists',
                           extra_tags='alert alert-danger')
            return render(req, REGISTER_PAGE)
            
        user = Register(
            name=name, email=username, password=password,
            confirm_password=c_password, usertype=utype,
            pno=pno, addr=addr,
            is_digilocker_verified=is_verified,
            aadhaar_number=aadhaar
        )
        user.save()
        messages.success(req, 'User registered successfully with DigiLocker Verification!',
                         extra_tags='alert alert-success')
        return render(req, LOGIN_PAGE)
    return render(req, REGISTER_PAGE)


def logout_user(req):
    req.session.flush()
    return redirect('index')


# method to add land details
def add_land(req):
    form = Land()
    if req.method == 'POST':
        dc=Register.objects.filter(email=req.session['email'])
        form = Land(req.POST, req.FILES)
        if form.is_valid():
            area = form.cleaned_data.get('land_area')
            cost = form.cleaned_data.get('cost_unit')
            photo = form.cleaned_data.get('photo')

            # --- AI Simultaneous Verification (Scam Prevention) ---
            try:
                model = genai.GenerativeModel('gemini-2.5-flash')
                prompt = """
                Analyze this land registration document. 
                Extract the following information and return ONLY a valid JSON object:
                {
                    "land_area": "Area in numbers only (e.g., 1000) if found, else 0",
                    "cost_unit": "Price/Cost in numbers only if found, else 0",
                    "fraud_warning": "Analyze signatures, stamps, and standard clauses. If anything looks suspicious or forged, write a short warning here. Otherwise, leave empty."
                }
                """
                photo.seek(0)
                file_data = photo.read()
                photo.seek(0) # Reset pointer so Django can still save it later
                mime_type = photo.content_type
                
                image_part = {"mime_type": mime_type, "data": file_data}
                response = model.generate_content([prompt, image_part])
                
                text = response.text
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                    
                data = json.loads(text)
                ai_area = float(data.get("land_area", 0))
                ai_cost = float(data.get("cost_unit", 0))
                fraud_warning = data.get("fraud_warning", "")

                # Reject scams or mismatches immediately
                if fraud_warning and fraud_warning.strip():
                    messages.error(req, f'Verification Failed (Scam Alert): {fraud_warning}', extra_tags='alert alert-danger')
                    return render(req, ADD_LAND_PAGE, {"form": form})

                if ai_area > 0 and abs(area - ai_area) > (area * 0.15): # 15% tolerance for parsing variance
                    messages.error(req, f'Discrepancy: Entered area ({area}) does not match the document ({ai_area}).', extra_tags='alert alert-danger')
                    return render(req, ADD_LAND_PAGE, {"form": form})
                
                if ai_cost > 0 and abs(cost - ai_cost) > (cost * 0.15):
                    messages.error(req, f'Discrepancy: Entered price ({cost}) does not match the document ({ai_cost}).', extra_tags='alert alert-danger')
                    return render(req, ADD_LAND_PAGE, {"form": form})

            except Exception as e:
                messages.error(req, f'AI Document Verification error: Could not read document ({str(e)})', extra_tags='alert alert-danger')
                return render(req, ADD_LAND_PAGE, {"form": form})
            # --- End AI Verification ---

            # ML Fraud Detection based on ratio
            if FraudDetector.get_instance().is_suspicious(area, cost):
                messages.warning(req, 'Warning: This property was flagged as potentially suspicious by the Machine Learning Price/Area model.', extra_tags='alert alert-warning')

            form.save(commit=False)
            hashed_id = hashlib.sha256(
                    str(form.instance.toJson()).encode()).hexdigest()
            
            form.instance.owner_name=dc[0].name
            form.instance.owner_email=req.session['email']
            form.instance.owner_number=dc[0].pno
            form.save()
            
            # Now we have ID
            base_url = req.build_absolute_uri('/')[:-1]
            verify_url = f"{base_url}/verify/{form.instance.id}"
            
            qr = segno.make(verify_url)
            path = os.path.join(os.getcwd(),'static',
                                    'images', f'{hashed_id}.png')
            qr.save(path, scale=10)
            form.instance.image = f'{hashed_id}.png'
            form.save()
            
            # Check if tx_hash was provided by frontend (MetaMask)
            frontend_tx_hash = req.POST.get('tx_hash')
            
            if frontend_tx_hash:
                 form.instance.tx_hash = frontend_tx_hash
                 form.instance.save()
            else:
                try:
                    tx_hash = Blockchain.get_instance().register_land(
                        form.instance.id, 
                        form.instance.address, 
                        form.instance.land_area, 
                        form.instance.cost_unit,
                        form.instance.ipfs_hash or ""
                    )
                    if tx_hash:
                        form.instance.tx_hash = tx_hash
                        form.instance.save()
                except Exception as e:
                    print(f"Blockchain Error: {e}")
            messages.success(req, 'Land details added successfully',
                                extra_tags='alert alert-success')
            return redirect('addland')
        else:
             print("Form Invalid:", form.errors) # Debug
      
    return render(req, ADD_LAND_PAGE, {"form": form})


def sellerhome(req):
    return redirect('sellerhome')

from django.db.models import Q

def view_land(req):
    lands = Landdetails.objects.filter(land_area__gt=0)
    search_query = req.GET.get('search', '').strip()
    if search_query:
        lands = lands.filter(Q(landmark__icontains=search_query) | Q(address__icontains=search_query))
    return render(req, VIEW_LAND_DETAILS, {"land": lands, "search_query": search_query})


def request_land(req, id):
    if req.method == 'POST':
        total_amount = req.POST['total_amount']
        total_land = req.POST['total_land']
        buyer = Register.objects.get(email=req.session['email'])
        land = Landdetails.objects.get(id=id)
        LandRequest.objects.create(buyer=buyer, land=land, total_amount=total_amount, total_land=total_land)
        messages.success(req, 'Request sent successfully',extra_tags='alert alert-success')
        return redirect('viewland')
    else:
        land = Landdetails.objects.get(id=id)
        return render(req, REQUST_LAND_PAGE, {"land": land})

def view_land_requests(req):
    return render(req, VIEW_LAND_REQUSTS, {"lands": LandRequest.objects.filter(land__owner_email=req.session['email'],status='pending')})

def update_request(req,id):
    l_request = LandRequest.objects.get(id=id)
    land = Landdetails.objects.get(id=l_request.land.id)
    status = req.GET["status"]
    if status == "accept":
        if land.land_area >= l_request.total_land:
            land.land_area = land.land_area - l_request.total_land
            land.save()
            l_request.status = "accepted"
            l_request.save()
            return redirect('viewrequest')
        else:
            return redirect('viewrequest')
    else:
        l_request.status = "rejected"
        l_request.save()
        return redirect('viewrequest')
    

def buyer_landrequest(req):
    return render(req, BUYER_LAND_REQUESTS, {"lands": LandRequest.objects.filter(buyer__email=req.session['email'])})


def add_registration(req):
    land_requests = LandRequest.objects.filter(land__owner_email=req.session['email'] , status='accepted')
    return render(req, LAND_REGISTRATION, {'land_requests': land_requests})


def seller_lands(req):
    lands = Landdetails.objects.filter(owner_email=req.session['email'])
    return render(req, SELLER_LANDS, {'lands': lands})

def register_land(req,id):
    land_request = LandRequest.objects.get(id=id)
    owner = Register.objects.get(email=req.session['email'])
    

    registration = LandRegistration(land=land_request.land, buyer_name = land_request.buyer.name,
                                    buyer_email = land_request.buyer.email,
                                    buyer_number = land_request.buyer.pno,
                                    total_land = land_request.total_land,
                                    total_amount = land_request.total_amount,
                                    seller = owner)
    
    # save the pdf file

    registration.save()
    open(f"{os.getcwd()}/static/pdf/{registration.id}.pdf", "x")

    pdf = canvas.Canvas(f"{os.getcwd()}/static/pdf/{registration.id}.pdf")
    pdf.drawString(100, 800, f"Land Id: {registration.land.id}")
    pdf.drawString(100, 700, f"Land Location: {registration.land.address}")
    pdf.drawString(100, 650, f"Land Price: {registration.total_amount}")
    pdf.drawString(100, 600, f"Land Owner Name: {registration.seller.name}")
    pdf.drawString(100, 550, f"Land Owner Email: {registration.seller.email}")
    pdf.drawString(100, 500, f"Land Owner Number: {registration.seller.pno}")
    pdf.drawString(100, 450, f"Buyer Name: {registration.buyer_name}")
    pdf.drawString(100, 400, f"Buyer Email: {registration.buyer_email}")
    pdf.drawString(100, 350, f"Buyer Number: {registration.buyer_number}")
    pdf.drawString(100, 300, f"Total Land: {registration.total_land} sq.ft")
    pdf.drawString(100, 250, f"Total Amount: Rs {registration.total_amount} /-")
    pdf.drawString(100, 200, f"Regisered Date: {registration.date}")
    pdf.save()
    registration.pdf_name = f"{registration.id}.pdf"
    registration.save()
    
    try:
        pass
    except Exception as e:
        print(f"Blockchain Error: {e}")

    land_request.status = "registered"
    land_request.save()
    return redirect('add_registration')

def delete_land(req,id):
    land = Landdetails.objects.get(id=id)
    land.delete()
    return redirect('seller_lands')


def buyer_registrations(req):
    registrations = LandRegistration.objects.filter(buyer_email=req.session['email'])
    return render(req, BUYER_REGISTRATIONS, {'registrations': registrations})

def verify_land(req, id):
    try:
        land = Landdetails.objects.get(id=id)
        try:
            contract_address, _ = Blockchain.get_instance().get_contract_details()
        except:
            contract_address = "Not Deployed"
        return render(req, 'verify.html', {"land": land, "contract_address": contract_address})
    except Landdetails.DoesNotExist:
        return redirect('index')

def dashboard_view(req):
    total_lands = Landdetails.objects.count()
    verified_lands = Landdetails.objects.filter(tx_hash__isnull=False).exclude(tx_hash__exact='').count()
    total_value = 0
    for l in Landdetails.objects.all():
        if l.cost_unit: total_value += l.cost_unit
    
    context = {
        'total_lands': total_lands,
        'verified_lands': verified_lands,
        'total_value': total_value
    }
    return render(req, 'dashboard.html', context)

# --- AI / LLM Integration Views ---

from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def analyze_document(req):
    if req.method == 'POST' and req.FILES.get('document'):
        try:
            doc_file = req.FILES['document']
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            prompt = """
            Analyze this land registration document. 
            Extract the following information and return ONLY a valid JSON object:
            {
                "owner_name": "Name of the owner if found, else empty",
                "land_area": "Area in numbers only (e.g., 1000) if found, else 0",
                "cost_unit": "Price/Cost in numbers only if found, else 0",
                "govt_valuation": "Any official or guideline valuation mentioned in numbers only, else 0",
                "fraud_warning": "Analyze signatures, stamps, and standard clauses. If anything looks suspicious or forged, write a short warning here. Otherwise, leave empty."
            }
            """
            
            # Read file and prepare for Gemini vision
            file_data = doc_file.read()
            mime_type = doc_file.content_type
            
            # Build part for Gemini
            image_part = {
                "mime_type": mime_type,
                "data": file_data
            }
            
            response = model.generate_content([prompt, image_part])
            
            # Clean response text to ensure JSON parsing
            text = response.text
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
                
            data = json.loads(text)
            return JsonResponse({'status': 'success', 'data': data})
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'Invalid request or missing document'}, status=400)

@csrf_exempt
def chat_bot(req):
    if req.method == 'POST':
        try:
            body = json.loads(req.body)
            user_message = body.get('message', '')
            
            # Fetch land details from the database to give the AI context
            lands = Landdetails.objects.all()
            land_info_list = []
            for land in lands:
                status = 'Verified on Blockchain' if land.tx_hash else 'Unverified'
                govt_val = land.govt_valuation if land.govt_valuation else 0
                land_info_list.append(f"- Land ID {land.id}: {land.land_area} sq ft at {land.address}, Landmark: {land.landmark}, Asking Price: Rs. {land.cost_unit}, Official Govt Valuation: Rs. {govt_val}. Status: {status}")
            
            land_context = "\n".join(land_info_list)

            model = genai.GenerativeModel('gemini-2.5-flash')
            context = f"""
            You are a helpful AI assistant for a Blockchain-based Land Registration System in India.
            You help users understand how to register land, how blockchain ensures security, and answer questions about specific properties available.
            
            Here is the current list of lands available in our database:
            {land_context}
            
            When a user asks about a property, always compare the "Asking Price" to the "Official Govt Valuation" to help them determine if the seller's demand is fair or overpriced.
            CRITICAL INSTRUCTION: If the user explicitly asks to see lands, asks what is available, or asks about lands near a specific landmark, you MUST include this exact markdown link at the end of your response: [Show Lands](/viewland/?search=LANDMARK_NAME) where LANDMARK_NAME is the specific landmark they asked about, replacing spaces with %20. (Omit the ?search= parameter if they just asked generally to see all lands).
            
            Keep your answers concise, friendly, and helpful. Do not mention that you are an AI model.
            User Message: """
            
            prompt = context + user_message
            response = model.generate_content(prompt)
            
            return JsonResponse({'status': 'success', 'reply': response.text})
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

@csrf_exempt
def land_insights(req, id):
    try:
        land = Landdetails.objects.get(id=id)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        Analyze this piece of land for potential buyers:
        - Location/Landmark: {land.landmark} (Address: {land.address})
        - Area: {land.land_area} sq.ft
        - Price: Rs {land.cost_unit}
        
        Based on this data, provide a very short, bulleted insight/advice for the buyer. 
        Focus on whether the price-to-area ratio seems balanced, and what common risks to check for in this transaction.
        Keep it under 3 bullet points.
        """
        
        response = model.generate_content(prompt)
        return JsonResponse({'status': 'success', 'insights': response.text})
        
    except Landdetails.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Land not found'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)