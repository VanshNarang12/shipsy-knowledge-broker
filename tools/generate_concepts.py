#!/usr/bin/env python3
"""One-off generator for draft OKF concepts sourced from code evidence.

Every fact in here traces to a source file discovered during the backend_repos sweep.
Anything NOT evidenced is left as an explicit "Not yet documented" gap — nothing is invented.
All concepts are emitted as status: draft with a `generated` (machine) block and NO `verified`
block, per the KB trust model: a human must confirm against the cited sources and add
verification on merge.
"""
from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OKF = ROOT / "okf"
TIMESTAMP = "2026-08-07T00:00:00Z"
STALE = "2026-11-05"
MODEL = "claude-opus-4-8"

OWNERS = {
    "carriers": "carrier-integrations",
    "channels": "channel-integrations",
    "payments": "payments-integrations",
    "comms": "platform-integrations",
    "geo": "routing",
    "exim": "exim",
    "customer-systems": "solutions-engineering",
    "kyc": "platform-integrations",
}

DIR_BLURB = {
    "carriers": "Courier and carrier integrations — booking, labels, manifests, tracking.",
    "channels": "Marketplaces, storefronts and POS/OMS systems Shipsy ingests orders from.",
    "payments": "Payment gateways Shipsy collects through or reconciles against.",
    "comms": "SMS, WhatsApp, voice, email, push and alerting providers.",
    "geo": "Geocoding, places, directions and addressing providers.",
    "exim": "Customs, ports and international-freight / EDI systems.",
    "customer-systems": "Customer ERP/WMS integration patterns (name the pattern, not the customer).",
    "kyc": "KYC / identity-verification and OTP partner APIs.",
}


def yaml_list(items):
    return "[" + ", ".join(items) + "]"


def render(c):
    """c is a dict describing one concept."""
    fm = []
    fm.append("---")
    fm.append(f"type: {c['type']}")
    fm.append(f"title: {c['title']}")
    fm.append(f"description: {c['description']}")
    fm.append(f"owner: {OWNERS[c['folder']]}")
    fm.append(f"timestamp: {TIMESTAMP}")
    fm.append("status: draft")
    fm.append(f"stale_after: {STALE}")
    fm.append("generated:")
    fm.append("  actor: machine")
    fm.append(f"  name: {MODEL}")
    fm.append("  note: Drafted from code evidence during the backend_repos sweep. UNVERIFIED.")
    fm.append("sources:")
    for s in c["code"]:
        fm.append(f"  - {s}")
    if c.get("repos"):
        fm.append(f"repos: {yaml_list(c['repos'])}")
    fm.append(f"tags: {yaml_list(c['tags'])}")
    fm.append("---")

    body = []
    body.append(f"\n## What this is\n\n{c['overview']}\n")
    if c.get("note"):
        body.append(f"> **Note:** {c['note']}\n")
    body.append("## Where it lives in code\n")
    for loc in c["code"]:
        body.append(f"- `{loc}`")
    body.append("")
    body.append("## Endpoints / hosts observed\n")
    if c.get("hosts"):
        for h in c["hosts"]:
            body.append(f"- `{h}`")
    else:
        body.append("_None captured during the sweep — verify against the source files above._")
    body.append("")
    body.append("## Authentication (observed)\n")
    body.append(c.get("auth") or "_Not yet documented — verify against the source files above._")
    body.append("")
    body.append("## Not yet documented\n")
    body.append(
        "Field mappings, retry/idempotency behaviour, error handling, rate limits and the exact "
        "credential locations are **not** captured here. Confirm against the cited source files "
        "before relying on this concept."
    )
    body.append("")
    body.append("## Provenance\n")
    body.append(
        "> Drafted by a model from code evidence. **Unverified** — there is no `verified` block. "
        "A human must confirm the claims above against the cited sources and add verification "
        "(`actor: human`) on merge to promote this to `stable`."
    )
    body.append("")
    return "\n".join(fm) + "\n" + "\n".join(body)


# ── The evidenced concepts ──────────────────────────────────────────────────────
C = []

def add(**kw):
    C.append(kw)

# ---- CARRIERS ----
add(folder="carriers", slug="dtdc", type="Integration", title="DTDC",
    description="DTDC courier APIs — booking (CTBS/FirstMile), EDD, routing labels, tracking, settlement.",
    tags=["carrier", "dtdc", "booking", "tracking"],
    repos=["online-booking-backend", "alpha-online-booking-backend-v2", "alpha-projectx",
           "alpha-download-handler", "alpha-consignment-label", "alpha-scripts", "kafka-service"],
    overview="Shipsy's deepest carrier integration. Covers CTBS/FirstMile order booking, EDD "
             "(expected delivery date), routing-label generation, SmartTrack tracking, e-wallet, "
             "HSN search and settlement webhooks. Present across many repos.",
    note="DTDC is also the hosting customer/tenant for several of these repos, so whether its APIs "
         "count as a third-party carrier integration or customer infrastructure is a judgment call.",
    code=[
        "online-booking-backend/app/lib/DTDC-integration.js (and V2, -int, -CPDP, -DP variants)",
        "alpha-projectx/lib/dtdc-delivery-manifest-helper.js",
        "alpha-projectx/lib/dtdc-settlement-webhook-helper.js",
        "alpha-projectx/server/application-config.js (DTDC endpoint block)",
        "alpha-download-handler/src/bulk-label-handler/consignment-routing-label-handler/consignment-routing-label-handler-dtdc.ts",
        "alpha-online-booking-backend-v2/config.json (DTDC endpoints)",
        "alpha-consignment-label/app/api/printEpod.js (dtdcDrsUrl DRS/POD images)",
    ],
    hosts=[
        "https://firstmileapi.dtdc.com", "https://dtdcstgapi.dtdc.com/dtdc-api/...",
        "https://dtdcstagingapi.dtdc.com/smarttrackapi/...", "https://edd-staging-api.dtdc.com",
        "https://ewallet-qa.dtdc.com", "https://testapi.dtdc.com/routing-label/...",
        "https://ctbsplusapi.dtdc.com", "https://intrauat.dtdc.co.in/srfmodule/api/srf_validation.asp",
        "https://devgw.dtdc.com:8443 (HSN search)", "k-connect-shipsydev.dtdc.com:9092 (Kafka broker)",
    ],
    auth="CTBS auth-token flow (authenticate call → token used on subsequent requests); DRS/POD "
         "image API uses an `ApiKey` header. Exact credential storage not captured.")

add(folder="carriers", slug="aramex", type="Integration", title="Aramex",
    description="Aramex shipping, tracking and customs vendor-sync APIs.",
    tags=["carrier", "customs", "aramex", "tracking"],
    repos=["alpha-projectx", "seller-profile-service"],
    overview="Aramex integration spanning shipment tracking, sticker/label validation and a customs "
             "vendor-sync flow (FormData POST to Aramex customs).",
    code=[
        "seller-profile-service/src/vendorsync/vendorsync.service.ts (handleAramexVendorSync)",
        "seller-profile-service/src/vendorsync/constants.ts (customer/bank/doc-type mappings)",
        "alpha-projectx/server/application-config.js (ARAMEX_TRACKING_URL, ARAMEX_STICKER_VALIDATION_URL)",
    ],
    hosts=["https://customs.in.aramex.net (vendor sync)",
           "https://ws.aramex.net/ShippingAPI.V2/Tracking/Service"],
    auth="Vendor-sync uses USERNAME / PASSWORD / ACCOUNT_NUMBER from ARAMEX_VENDOR_SYNC_INTEGRATION_CONFIG. "
         "Sticker validation uses a configured token.")

add(folder="carriers", slug="india-post", type="Integration", title="India Post (CEPT)",
    description="India Post / Government of India CEPT booking APIs (labelled 'Asendia India Post' in code).",
    tags=["carrier", "india-post", "cept", "customs"],
    repos=["seller-profile-service"],
    overview="Booking integration with India Post via the Government of India CEPT API gateway, "
             "with a token cache and retry logic.",
    code=["seller-profile-service/src/vendorsync/vendorsync.service.ts (handleAsendiaIndiaPostVendorSync)"],
    hosts=["https://apiservices.cept.gov.in/... (AUTHENTICATE / CREATE / DOCUMENT / UPDATE URLs)"],
    auth="Token-based (authenticate URL yields a token, cached and refreshed with retry). "
         "Config: INDIA_POST_CONFIG.")

add(folder="carriers", slug="shadowfax", type="Integration", title="Shadowfax",
    description="Shadowfax last-mile carrier — outbound booking plus inbound status webhook.",
    tags=["carrier", "last-mile", "shadowfax", "webhook"],
    repos=["alpha-projectx"],
    overview="Last-mile delivery carrier (India). Outbound URI-driven client plus an inbound "
             "consignment status-update webhook adapter.",
    code=[
        "alpha-projectx/common/domain-models/third-party-vendors/shadowfax.js",
        "alpha-projectx/common/domain-models/consignment-handler/consignment-status-update-webhook/org-generic-status-update-webhook/shadowfax-webhook-integration.js",
    ],
    hosts=[], auth=None)

add(folder="carriers", slug="grab", type="Integration", title="Grab",
    description="Grab on-demand delivery / TMS carrier (South-East Asia).",
    tags=["carrier", "on-demand", "grab", "sea"],
    repos=["alpha-projectx"],
    overview="On-demand delivery carrier for South-East Asia, with a TMS variant.",
    code=["alpha-projectx/common/domain-models/third-party-vendors/grab.js",
          "alpha-projectx/common/domain-models/third-party-vendors/grab-tms.js"],
    hosts=[], auth=None)

add(folder="carriers", slug="zajil", type="Integration", title="Zajil",
    description="Zajil carrier integration (Saudi Arabia).",
    tags=["carrier", "zajil", "saudi"],
    repos=["alpha-projectx"],
    overview="Carrier integration for Saudi Arabia.",
    code=["alpha-projectx/common/domain-models/third-party-vendors/zajil.js"],
    hosts=[], auth=None)

add(folder="carriers", slug="ajoul-sab", type="Integration", title="Ajoul / SAB",
    description="Ajoul / SAB carrier integration (Saudi Arabia).",
    tags=["carrier", "ajoul", "sab", "saudi"],
    repos=["alpha-projectx"],
    overview="Carrier integration for Saudi Arabia (references a SAB integration email config).",
    code=["alpha-projectx/common/domain-models/third-party-vendors/ajoul.js"],
    hosts=[], auth=None)

add(folder="carriers", slug="dhl-jeebly", type="Integration", title="DHL (via Jeebly Ship)",
    description="DHL shipment data consumed via the 'Jeebly Ship' customer integration.",
    tags=["carrier", "dhl", "jeebly"],
    repos=["alpha-projectx"],
    overview="Parses DHL shipment data (BPIShipmentQueryResponse format) through a 'Jeebly Ship' "
             "customer integration; maintains a DHL collection log.",
    code=[
        "alpha-projectx/common/domain-models/consignment-handler/consignment-data-fetch/customer-integration/jeebly-dhl.js",
        "alpha-projectx/common/models/dhl-shipment-collection-log.js",
    ],
    hosts=[], auth=None)

add(folder="carriers", slug="shipmentlink", type="Integration", title="ShipmentLink (Evergreen)",
    description="ShipmentLink ocean-container tracking (Evergreen), accessed via OCR captcha solving.",
    tags=["carrier", "ocean", "container-tracking", "evergreen"],
    repos=["lambda-scripts"],
    overview="Ocean container tracking on ShipmentLink (Evergreen). A lambda downloads and OCRs the "
             "site captcha to enable tracking.",
    code=["lambda-scripts/container_tracking_ocr/main.py",
          "lambda-scripts/tesseract_and_opencv_lambda/lambda_function.py"],
    hosts=["https://www.shipmentlink.com/servlet/TUF1_CaptchaUtils"],
    auth="No API key — captcha is solved via OCR to access the tracking site.")

add(folder="carriers", slug="clickpost", type="Integration", title="Clickpost",
    description="Clickpost shipping aggregator — softdata push, cancellation, and inbound status webhook.",
    tags=["carrier", "aggregator", "clickpost", "webhook"],
    repos=["alpha-projectx"],
    overview="Shipping aggregator that fronts multiple carriers. Integrated via the softdata mapping "
             "layer for booking/cancellation plus an inbound status-update webhook.",
    code=[
        "alpha-projectx/common/models/external-api-parts/softdata/integration-softdata-mapping/clickpost-softdata-utils.js",
        "alpha-projectx/.../cancellation/integration-mapping/clickpost-cancellation-utils.js",
        "alpha-projectx/.../org-generic-status-update-webhook/clickpost-webhook-integration.js",
    ],
    hosts=[], auth=None)

# ---- CHANNELS ----
add(folder="channels", slug="shopify", type="Integration", title="Shopify",
    description="Shopify sales-channel integration via the official Shopify SDKs and webhooks.",
    tags=["channel", "ecommerce", "shopify", "webhook"],
    repos=["shopify-v3", "alpha-projectx"],
    overview="Shopify storefront integration. shopify-v3 is a dedicated app built on the official "
             "@shopify SDKs (REST admin API + webhooks + GDPR webhooks), instantiating a Shopify app "
             "per organisation. alpha-projectx also has Shopify order/webhook handling.",
    code=[
        "shopify-v3/web/shopify.js (@shopify/shopify-api, @shopify/shopify-app-express)",
        "shopify-v3/web/config.js (per-org apiKey/apiSecret), web/gdpr.js",
        "alpha-projectx/common/models/external-api-parts/shopify-integration/ (token/util files)",
        "alpha-projectx/common/domain-models/ecom-plugin-handler/shopify-webhook-helper.js",
    ],
    hosts=["Shopify REST Admin API (LATEST_API_VERSION per @shopify/shopify-api)"],
    auth="Per-store OAuth access tokens; per-organisation apiKey/apiSecret in config. Exact "
         "credential storage not captured.")

add(folder="channels", slug="woocommerce", type="Integration", title="WooCommerce",
    description="WooCommerce storefront order ingestion.",
    tags=["channel", "ecommerce", "woocommerce"],
    repos=["alpha-projectx"],
    overview="WooCommerce storefront integration with an org-level util and a queue processor.",
    code=["alpha-projectx/common/models/external-api-parts/woocommerce-integration/ (woocommerce-org-level-util.js, woocommerce-queue-processor.js, woocommerce-constants.js)"],
    hosts=[], auth=None)

add(folder="channels", slug="flipkart", type="Integration", title="Flipkart",
    description="Flipkart marketplace integration with inbound status webhook.",
    tags=["channel", "marketplace", "flipkart", "webhook"],
    repos=["alpha-projectx"],
    overview="Flipkart marketplace integration, including an inbound status-update webhook adapter.",
    code=[
        "alpha-projectx/common/models/client-integration-parts/flipkart-integration-parts/",
        "alpha-projectx/.../org-generic-status-update-webhook/flipkart-webhook-integration.js",
    ],
    hosts=[], auth=None)

add(folder="channels", slug="lazada", type="Integration", title="Lazada",
    description="Lazada marketplace integration (South-East Asia).",
    tags=["channel", "marketplace", "lazada", "sea"],
    repos=["alpha-projectx"],
    overview="Lazada marketplace integration (SEA): cancellation API, softdata push, dimension "
             "updates. Has a dedicated Slack alert webhook.",
    code=["alpha-projectx/common/models/lazada-integration-parts/ (lazada-cancellation-api.js, lazada-softdata-api.js, lazada-send-dimention-update.js)"],
    hosts=[], auth=None)

add(folder="channels", slug="unicommerce", type="Integration", title="Unicommerce",
    description="Unicommerce OMS aggregator integration.",
    tags=["channel", "oms", "unicommerce"],
    repos=["alpha-projectx"],
    overview="Order-management-system aggregator integration.",
    code=["alpha-projectx/common/models/unicommerce-integration-parts/unicommerce-api.js"],
    hosts=[], auth="Uses UNICOMMERCE_JWT_SECRET (JWT-based).")

add(folder="channels", slug="ondc", type="Integration", title="ONDC",
    description="ONDC (Open Network for Digital Commerce) integration — India open network.",
    tags=["channel", "ondc", "open-network", "india"],
    repos=["alpha-projectx"],
    overview="ONDC open-network integration: registry lookup with cache, reconciliation/settlement, "
             "and issue/grievance handling.",
    code=["alpha-projectx/common/models/ondc-integration-parts/ (ondc-api.js, ondc-lookup-registry-cache-helper.js, ondc-recon-settlement.js, ondc-issue-grievance.js)"],
    hosts=[], auth=None)

add(folder="channels", slug="awok", type="Integration", title="AWOK",
    description="AWOK marketplace (Middle East) — outbound delivered-consignment event push.",
    tags=["channel", "marketplace", "awok", "middle-east"],
    repos=["lambda-scripts"],
    overview="Middle-East marketplace. An S3-image-triggered lambda pulls request details from "
             "ProjectX and POSTs delivered-consignment events (with a base64 POD image) to AWOK.",
    code=["lambda-scripts/awokConsignmentEventIntegration/handler.js (sendAWOKConsignmentEvent)"],
    hosts=[], auth=None)

add(folder="channels", slug="urbanpiper", type="Integration", title="UrbanPiper",
    description="UrbanPiper food-ordering/POS aggregator integration.",
    tags=["channel", "pos", "food", "urbanpiper"],
    repos=["alpha-projectx"],
    overview="Food-ordering / POS aggregator, integrated via the softdata mapping layer.",
    code=["alpha-projectx/common/models/external-api-parts/softdata/integration-softdata-mapping/urbanpiper-softdata-utils.js"],
    hosts=[], auth=None)

add(folder="channels", slug="posist", type="Integration", title="Posist",
    description="Posist restaurant-POS integration.",
    tags=["channel", "pos", "food", "posist"],
    repos=["alpha-projectx"],
    overview="Restaurant POS integration via the softdata mapping layer, plus an OMS subscription handler.",
    code=["alpha-projectx/common/models/external-api-parts/softdata/integration-softdata-mapping/posist-softdata-utils.js",
          "alpha-projectx/common/domain-models/integration-marketplace/order-management-subscription-module/posist-handler.js"],
    hosts=[], auth=None)

add(folder="channels", slug="ncr-aloha", type="Integration", title="NCR (Aloha POS)",
    description="NCR Aloha POS integration.",
    tags=["channel", "pos", "food", "ncr", "aloha"],
    repos=["alpha-projectx"],
    overview="NCR Aloha POS integration via softdata mapping, with a consignment-action handler and "
             "an OMS subscription handler.",
    code=["alpha-projectx/common/models/external-api-parts/softdata/integration-softdata-mapping/ncr-softdata-utils.js",
          "alpha-projectx/.../integration-consignment-action-handlers/ncr-consignment-action-handler.js"],
    hosts=[], auth=None)

add(folder="channels", slug="kfg", type="Integration", title="KFG",
    description="KFG order/heartbeat integration and inbound adapter (vendor unconfirmed).",
    tags=["channel", "pos", "kfg", "uncertain"],
    repos=["alpha-projectx", "lambda-scripts"],
    overview="A KFG order/heartbeat integration in projectx, plus a lambda that receives POSTs from "
             "the 'KFG system' and forwards them to ProjectX external APIs.",
    note="The actual vendor behind 'KFG' could not be confirmed from the code — likely a specific "
         "food-group customer. Verify before publishing.",
    code=["alpha-projectx/common/models/external-api-parts/kfg-integration/ (kfg-order-handler.js, kfg-heartbeat-api.js)",
          "lambda-scripts/kfg-integration/index.js (inbound adapter → ProjectX /api/external/...)"],
    hosts=[], auth=None)

# ---- PAYMENTS ----
add(folder="payments", slug="razorpay", type="Integration", title="Razorpay",
    description="Razorpay payment gateway — payment callbacks and UPI, with signature verification.",
    tags=["payment", "razorpay", "upi"],
    repos=["alpha-projectx", "alpha-project-raven"],
    overview="Razorpay payment gateway. Verifies razorpaySignature / razorpayChecksumSignature on "
             "callbacks; UPI handler; rider-app payment helper.",
    code=["alpha-projectx/common/models/external-api-parts/payment-callback/index.js, upi-handler.js",
          "alpha-projectx/common/models/riderapp-parts/payment-parts/razorpay-helper.js",
          "alpha-project-raven/common/models/pgmodel.js"],
    hosts=[], auth="Signature/checksum verification on callbacks.")

add(folder="payments", slug="paytm", type="Integration", title="Paytm",
    description="Paytm payment gateway — checksum-based redirect flow and QR/transaction-status APIs.",
    tags=["payment", "paytm", "qr"],
    repos=["online-booking-backend", "alpha-projectx"],
    overview="Paytm payment gateway. Checksum/crypt redirect flow in online-booking; QR-code create, "
             "transaction-status and cancel APIs in projectx config.",
    code=["online-booking-backend/app/api/paytm/ (checksum.js, crypt.js, paytmConfig.js)",
          "alpha-projectx/server/application-config.js (PAYTM_CONFIG, PAYTM_CREATE_QR_CODE_URL, PAYTM_TRANSACTION_STATUS_URL, PAYTM_CANCEL_URL)"],
    hosts=["https://pguat.paytm.com (staging)"],
    auth="Checksum-based signing (Paytm checksum util).")

add(folder="payments", slug="payu", type="Integration", title="PayU (PayUMoney)",
    description="PayU / PayUMoney payment gateway with webhook notifications.",
    tags=["payment", "payu", "webhook"],
    repos=["online-booking-backend", "alpha-projectx", "alpha-project-raven"],
    overview="PayU / PayUMoney payment gateway, including a notifications webhook handler and a "
             "response processor.",
    code=["online-booking-backend/app/api/payment-gateways/payUMoney/payUMoneyNotifications.js",
          "alpha-project-raven/common/domain-models/payment-module/payment-gateway/payu/"],
    hosts=["https://secure.payu.in", "https://test.payu.in"],
    auth=None)

add(folder="payments", slug="tap-company", type="Integration", title="Tap Company",
    description="Tap Company payment gateway (Middle East).",
    tags=["payment", "tap", "middle-east"],
    repos=["alpha-project-raven"],
    overview="Tap Company payment gateway, dispatched via the payment-gateway-manager.",
    code=["alpha-project-raven/common/domain-models/payment-module/payment-gateway/tapcompany/"],
    hosts=["https://api.tap.company"], auth=None)

add(folder="payments", slug="myfatoorah", type="Integration", title="MyFatoorah",
    description="MyFatoorah payment gateway (Middle East).",
    tags=["payment", "myfatoorah", "middle-east"],
    repos=["alpha-project-raven"],
    overview="MyFatoorah payment gateway, dispatched via the payment-gateway-manager.",
    code=["alpha-project-raven/common/domain-models/payment-module/payment-gateway/myfatoorah/"],
    hosts=[], auth=None)

add(folder="payments", slug="checkout-com", type="Integration", title="Checkout.com",
    description="Checkout.com payment gateway.",
    tags=["payment", "checkout"],
    repos=["alpha-project-raven"],
    overview="Checkout.com payment gateway, dispatched via the payment-gateway-manager.",
    code=["alpha-project-raven/common/domain-models/payment-module/payment-gateway/checkout/"],
    hosts=[], auth=None)

add(folder="payments", slug="storepay", type="Integration", title="StorePay",
    description="StorePay payment gateway.",
    tags=["payment", "storepay"],
    repos=["alpha-project-raven"],
    overview="StorePay payment gateway, handled in the payment handler.",
    code=["alpha-project-raven/common/domain-models/payment-module/payment-handler.js"],
    hosts=["https://merchantapi-uat.storepay.live", "https://idsrv-uat.storepay.live"],
    auth=None)

# ---- COMMS ----
add(folder="comms", slug="sms-gateways", type="Integration", title="SMS gateways (multi-provider)",
    description="A multi-provider SMS dispatcher routing to 40+ external SMS gateways.",
    tags=["comms", "sms", "multi-provider"],
    repos=["alpha-project-raven", "alpha-projectx", "online-booking-backend"],
    overview="A large SMS abstraction that routes to many external gateways via a provider map / "
             "switch. Each provider hits a distinct external API host. Documented as one concept "
             "because they share one dispatcher; split per provider if needed.",
    note="40+ providers appear in the dispatcher. The list below is the subset with concrete "
         "host/handler evidence — it is not exhaustive.",
    code=["alpha-project-raven/lib/sms-helper.js (dispatcher + smsHandlers map)",
          "alpha-project-raven/common/domain-models/integration-marketplace/constant.js (provider catalog + doc URLs)",
          "alpha-projectx/lib/sms-helper.js (Twilio, 24x7SMS)"],
    hosts=["api.twilio.com (Twilio)", "alerts.kaleyra.com (Kaleyra)", "api.msg91.com (MSG91)",
           "api.unifonic.com (Unifonic)", "*.infobip.com (Infobip)", "api.taqnyat.sa (Taqnyat)",
           "api.connekio.com (Connekio)", "mshastra.com (Mobishastra)",
           "smsapi.24x7sms.com/api_2.0/SendSMS.aspx (24x7SMS)",
           "+ Exotel, Mobily, Msegat, BulkGate, SSL Wireless, SMS.to, Monty Mobile, Cequens, "
           "Vonage, SMSGlobal, Omantel, and more"],
    auth="Per-provider (API keys / sender IDs) from org/marketplace config.")

add(folder="comms", slug="whatsapp", type="Integration", title="WhatsApp (BSPs)",
    description="WhatsApp messaging via Airtel IQ, Kaleyra and Exotel business-solution providers.",
    tags=["comms", "whatsapp", "multi-provider"],
    repos=["alpha-project-raven", "alpha-projectx"],
    overview="WhatsApp messaging routed through multiple BSPs (Airtel IQ, Kaleyra, Exotel). Includes "
             "OFD (out-for-delivery) WhatsApp notifications via a DTDC notification API.",
    note="In alpha-projectx the WhatsApp BSP is org-config-driven and not hardcoded in the files "
         "inspected.",
    code=["alpha-project-raven/lib/whatsapp-helper.js",
          "alpha-project-raven/common/domain-models/whatsapp-module/whatsapp-message-handler.js",
          "alpha-project-raven/common/domain-models/ofd-whatsapp-communication/whatsapp-integration-api.js"],
    hosts=["iqwhatsapp.airtel.in (Airtel IQ)"],
    auth=None)

add(folder="comms", slug="exotel-voice", type="Integration", title="Exotel (voice / IVR)",
    description="Exotel cloud telephony — IVR/outbound calls and number masking.",
    tags=["comms", "voice", "ivr", "exotel"],
    repos=["alpha-project-raven", "alpha-projectx"],
    overview="Exotel cloud telephony for IVR/outbound calls and number masking.",
    code=["alpha-project-raven/common/models/controller/ivr-call-module.js (callExotelApi)",
          "alpha-project-raven/common/domain-models/exotel-handler/exotel-queue-consumer.js",
          "alpha-projectx/common/domain-models/integration-marketplace/communications-module/number-masking-handler/"],
    hosts=["https://api.exotel.com/v1/Accounts/.../Calls/connect.json"],
    auth="Exotel account SID + token embedded in the request URL (basic-auth style).")

add(folder="comms", slug="ubona", type="Integration", title="Ubona (number masking)",
    description="Ubona telephony — number masking and (via config) TrueCaller enablement.",
    tags=["comms", "voice", "number-masking", "ubona"],
    repos=["alpha-projectx"],
    overview="Ubona telephony used for number masking; its org config also gates TrueCaller enablement.",
    code=["alpha-projectx/lib/number-masking/number-masking-call-request.js"],
    hosts=["https://enterprise.ubona.com/dtdc/numberMasking/make"],
    auth=None)

add(folder="comms", slug="truecaller", type="Integration", title="TrueCaller",
    description="TrueCaller caller-identity / call-records integration.",
    tags=["comms", "caller-id", "truecaller"],
    repos=["alpha-projectx", "alpha-scripts"],
    overview="TrueCaller integration: token fetch and call-record updates (via a proxy in "
             "alpha-scripts); enablement gated by Ubona org config in projectx.",
    code=["alpha-scripts/truecaller-call-records-handler/main.js (tokenUrl, updateRecordsUrl)",
          "alpha-projectx/common/domain-models/integration-marketplace/communications-module/true-caller-handler/add-records-for-processing.js"],
    hosts=[], auth="apiKey / keyId / clientId (token + update-records calls).")

add(folder="comms", slug="freshchat", type="Integration", title="Freshchat",
    description="Freshchat (Freshworks) live-chat integration.",
    tags=["comms", "live-chat", "freshchat"],
    repos=["alpha-project-raven"],
    overview="Freshchat live-chat integration referenced in the integration marketplace and WhatsApp helper.",
    code=["alpha-project-raven/common/domain-models/integration-marketplace/constant.js",
          "alpha-project-raven/lib/whatsapp-helper.js"],
    hosts=[], auth=None)

add(folder="comms", slug="fcm", type="Integration", title="Firebase Cloud Messaging (FCM)",
    description="Google FCM push notifications to Shipsy mobile apps.",
    tags=["comms", "push", "fcm", "firebase"],
    repos=["online-booking-backend", "alpha-projectx"],
    overview="Push notifications via Google Firebase Cloud Messaging.",
    code=["online-booking-backend/app/lib/fcmHelper.js",
          "alpha-projectx/lib/fcm/fcm-helper.js"],
    hosts=["https://fcm.googleapis.com/fcm/send"],
    auth="Legacy `Authorization: key=<FCM server key>` header (SMARTAPP_FCM_KEY / RIDER_APP_FCM_KEY).")

add(folder="comms", slug="transactional-email", type="Integration", title="Transactional email (multi-provider)",
    description="Pluggable transactional email via SendGrid, Mailgun, Sinch/ACL Emails and AWS SES.",
    tags=["comms", "email", "multi-provider"],
    repos=["seller-profile-service", "online-booking-backend", "alpha-projectx",
           "alpha-project-raven", "alpha-scripts", "lambda-scripts"],
    overview="Transactional email with runtime provider selection across SendGrid, Mailgun, "
             "Sinch (ACL Emails) and AWS SES. Documented as one concept because the providers are "
             "pluggable behind one mailing layer.",
    code=["seller-profile-service/src/mailing/services/ (sinch.mailing.service.ts, maingun.mailing.service.ts)",
          "online-booking-backend/app/lib/emailClient.js, app/lib/mail.js",
          "alpha-projectx/lib/mail-helper.js",
          "alpha-scripts/dtdc-email-service/helper.js"],
    hosts=["api.mailgun.net/v3/<domain>/messages (Mailgun; domain e.g. mailrly.dtdc.com)",
           "api-uat.aclemails.com/v1/mail/send (Sinch/ACL, Bearer auth)",
           "SendGrid API (SendGridAPIClient / @sendgrid/mail)", "AWS SES (@aws-sdk/client-ses)"],
    auth="Per-provider API keys; provider chosen at runtime.")

add(folder="comms", slug="slack", type="Integration", title="Slack",
    description="Slack incoming webhooks and file uploads for operational alerting.",
    tags=["comms", "alerting", "slack"],
    repos=["alpha-project-raven", "alpha-download-handler", "online-booking-backend",
           "alpha-projectx", "seller-profile-service", "alpha-scripts", "lambda-scripts"],
    overview="Operational alerting via Slack incoming webhooks (hooks.slack.com) and file uploads "
             "(files.upload). Used in nearly every repo.",
    code=["alpha-project-raven/lib/slack-sender.js",
          "alpha-download-handler/src/utilities.ts (uploadFileToSlack, sendToSlack)",
          "alpha-projectx/lib/helpfulls.js"],
    hosts=["https://hooks.slack.com/... (incoming webhooks)", "https://slack.com/api/files.upload"],
    auth="Webhook URLs and/or bot token per usage.")

add(folder="comms", slug="opsgenie", type="Integration", title="OpsGenie",
    description="OpsGenie alerting integration.",
    tags=["comms", "alerting", "opsgenie"],
    repos=["lambda-scripts"],
    overview="OpsGenie alerting — posts alerts to the OpsGenie v2 alerts API.",
    code=["lambda-scripts/opsgenie-notification/handler.js"],
    hosts=["https://api.opsgenie.com/v2/alerts"],
    auth="`Authorization: GenieKey <key>` header.")

# ---- GEO ----
add(folder="geo", slug="google-maps", type="Integration", title="Google Maps Platform",
    description="Google Maps geocoding, places, directions and static maps.",
    tags=["geo", "google-maps", "geocoding"],
    repos=["online-booking-backend", "alpha-projectx", "alpha-consignment-label", "lambda-scripts"],
    overview="Google Maps Platform used for geocoding, place text-search/autocomplete, directions "
             "(rider scoring) and static map images. Uses per-org and internal API keys.",
    code=["online-booking-backend/app/lib/google-maps.js, app/api/google-maps-api/",
          "alpha-projectx/lib/geocode/geocoding.js",
          "alpha-consignment-label/app/api/printEpod.js (static maps)",
          "lambda-scripts/jfl-scoring-lambda/jfl/jfl_rider_score.py (directions)"],
    hosts=["https://maps.googleapis.com/maps/api/geocode/json",
           "https://maps.googleapis.com/maps/api/place/textsearch/json",
           "https://maps.googleapis.com/maps/api/staticmap"],
    auth="API key (`key=` query param); GOOGLE_API_KEY / per-org keys.")

add(folder="geo", slug="what3words", type="Integration", title="what3words",
    description="what3words addressing (autosuggest / geocoding).",
    tags=["geo", "addressing", "what3words"],
    repos=["online-booking-backend", "alpha-projectx"],
    overview="what3words addressing via the autosuggest endpoint, exposed as a subscription handler.",
    code=["online-booking-backend/app/lib/what-3-words.js",
          "alpha-projectx/common/domain-models/integration-marketplace/geocoding-module/what3words-subscription-handler.js"],
    hosts=["<what3words base URL>/autosuggest"],
    auth="API key.")

# ---- EXIM ----
add(folder="exim", slug="saudi-customs-tabadul", type="Integration", title="Saudi Customs (Tabadul / FASAH)",
    description="Saudi customs EDI (Tabadul / FASAH / saudiedi.com) — XML manifests and declarations.",
    tags=["exim", "customs", "saudi", "edi", "tabadul"],
    repos=["alpha-projectx", "lambda-scripts"],
    overview="Saudi customs EDI integration. Builds/parses XML manifests and customs declarations "
             "using SAG EDI schema namespaces; lambda-scripts uploads via FTP through Windows .bat files.",
    code=["alpha-projectx/lib/customs-integration-helper.js",
          "alpha-projectx/lib/sample-tabadul-requests.js (saudiedi.com schema XML)",
          "lambda-scripts/tabadul/uploadScript.py + prodBatFiles/*.bat"],
    hosts=["www.saudiedi.com (EDI gateway)"],
    auth="customs_credentials config; FTP for file transfer.")

# ---- CUSTOMER-SYSTEMS ----
add(folder="customer-systems", slug="sap", type="Integration", title="SAP (outbound update)",
    description="Outbound update integration to a customer SAP system.",
    tags=["erp", "sap", "customer-system"],
    repos=["alpha-projectx"],
    overview="Outbound update integration pushing data to a customer SAP endpoint, plus SAP pickup "
             "master-data fields. Org/client-specific.",
    note="This is a customer ERP integration pattern — keep it about the pattern, not a named customer.",
    code=["alpha-projectx/server/application-config.js (SAPIntegrationUpdateEndpoint, SAPAuthUsername, SAPAuthPassword, saPickup_* fields)"],
    hosts=["<SAPIntegrationUpdateEndpoint> (configured)"],
    auth="Basic auth (SAPAuthUsername / SAPAuthPassword).")

# ---- KYC ----
add(folder="kyc", slug="kyc-kart", type="Integration", title="KYC Kart",
    description="KYC Kart identity verification — Aadhaar, PAN and GST validation.",
    tags=["kyc", "identity", "kyckart"],
    repos=["seller-profile-service"],
    overview="KYC / identity verification via KYC Kart: Aadhaar, PAN and GST validation. Default "
             "KYC strategy in the seller-profile service.",
    code=["seller-profile-service/src/kycverification/kycverification.service.ts (validateAadhaarFromKycKart, validatePanFromKycKart, validateGstFromKycKart)"],
    hosts=["https://api.kyckart.com"],
    auth="API key (KYC_KART_SERVICE_INTEGRATION_CONFIG).")

add(folder="kyc", slug="policybazaar-otp", type="Integration", title="PolicyBazaar 2FA/OTP",
    description="PolicyBazaar partner API for 2FA / OTP.",
    tags=["kyc", "otp", "2fa", "policybazaar"],
    repos=["alpha-project-raven"],
    overview="PolicyBazaar partner integration for 2FA / OTP (authenticate + 2FA API + handler).",
    code=["alpha-project-raven/common/domain-models/policybazaar-2fa-otp/ (authenticate-policybazaar.js, policybazaar-2fa-api.js, policybazaar-2fa-handler.js)"],
    hosts=[], auth="Authenticated partner API (authenticate step).")


# Concepts removed after review (kept out of the bundle; not recreated on re-run).
REMOVED = {
    "carriers/ajoul-sab", "carriers/clickpost", "carriers/grab", "carriers/shadowfax",
    "carriers/shipmentlink",
    "channels/awok", "channels/flipkart", "channels/kfg", "channels/lazada",
    "channels/ncr-aloha", "channels/posist", "channels/urbanpiper",
    "comms/exotel-voice", "comms/fcm", "comms/freshchat", "comms/opsgenie",
    "comms/truecaller", "comms/ubona",
    "exim/saudi-customs-tabadul",
    "geo/what3words",
    "kyc/policybazaar-otp",
    "payments/checkout-com", "payments/myfatoorah", "payments/paytm", "payments/razorpay",
    "payments/tap-company", "payments/storepay",
}
C = [c for c in C if f"{c['folder']}/{c['slug']}" not in REMOVED]

# Concepts enriched by hand: still listed in their domain index, but the generator must
# NOT overwrite the hand-authored .md file on re-run.
HAND_AUTHORED = {"carriers/dtdc", "carriers/aramex", "channels/shopify"}

# ── Emit files ────────────────────────────────────────────────────────────────
by_folder = {}
for c in C:
    by_folder.setdefault(c["folder"], []).append(c)

for folder, concepts in by_folder.items():
    d = OKF / folder
    d.mkdir(parents=True, exist_ok=True)
    for c in concepts:
        if f"{c['folder']}/{c['slug']}" in HAND_AUTHORED:
            continue  # hand-authored; do not clobber
        (d / f"{c['slug']}.md").write_text(render(c), encoding="utf-8")
    # domain index.md — NO frontmatter
    lines = [f"# {folder.replace('-', ' ').title()}", "", DIR_BLURB[folder], "", "## Concepts", ""]
    for c in sorted(concepts, key=lambda x: x["title"]):
        lines.append(f"- [{c['title']}](./{c['slug']}.md) — `{c['type']}` — {c['description']}")
    lines.append("")
    (d / "index.md").write_text("\n".join(lines), encoding="utf-8")
    # domain log.md
    log = [f"# Change log — {folder}", "", "## 2026-08-07", "",
           f"- Seeded {len(concepts)} draft concept(s) from the backend_repos code sweep "
           "(unverified; sourced from cited files).", ""]
    (d / "log.md").write_text("\n".join(log), encoding="utf-8")

# Folders that exist in the structure but currently have no concepts get a placeholder
# index.md (NO frontmatter) so navigation and validation stay clean.
for folder in OWNERS:
    if folder in by_folder:
        continue
    d = OKF / folder
    d.mkdir(parents=True, exist_ok=True)
    lines = [f"# {folder.replace('-', ' ').title()}", "", DIR_BLURB[folder], "",
             "## Concepts", "", "_None yet._", ""]
    (d / "index.md").write_text("\n".join(lines), encoding="utf-8")
    log = [f"# Change log — {folder}", "", "## 2026-08-07", "",
           "- Directory created; no concepts currently held.", ""]
    (d / "log.md").write_text("\n".join(log), encoding="utf-8")

print(f"Wrote {len(C)} concepts across {len(by_folder)} folders: "
      + ", ".join(f"{k}({len(v)})" for k, v in by_folder.items()))
