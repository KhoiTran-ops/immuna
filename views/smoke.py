import requests
import streamlit as st

from dojo import ui
from dojo.smoke import firewall_smoke_results
from dojo.storage import SupabaseStore
from views._components import hero


hero("SMOKE TESTS", "Check your deployment", "Verify database reads and firewall decisions.")

st.subheader("Supabase connection")
if st.button("Check Supabase"):
    store = ui.get_store()
    if not isinstance(store, SupabaseStore):
        st.warning("This service is using SQLite. Check SUPABASE_URL and SUPABASE_KEY in Render.")
    else:
        try:
            store.check_connection()
        except requests.HTTPError as error:
            status = error.response.status_code if error.response is not None else "unknown"
            st.error(f"Supabase returned HTTP {status}. Check its Render settings and database grants.")
        except requests.RequestException:
            st.error("The Supabase request did not complete. Check the project URL and availability.")
        else:
            st.success("Supabase accepted read requests for runs and antibodies.")

st.subheader("Firewall decisions")
st.caption("The cases use synthetic inputs and record decisions in memory.")
if st.button("Run firewall checks"):
    results = firewall_smoke_results()
    st.table(results)
    if all(case["passed"] for case in results):
        st.success("All firewall decisions and audit checks passed.")
    else:
        st.error("At least one firewall case failed. Compare the expected and actual results.")
