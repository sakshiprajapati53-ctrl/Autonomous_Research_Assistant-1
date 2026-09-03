import streamlit as st

from frontend.api import upload_pdf

st.title("Upload PDFs")


# =========================================================
# LOGIN CHECK
# =========================================================

if not st.session_state.get("logged_in", False):
    st.warning("Please login first.")
    st.stop()


st.info(
    f"Logged in as: {st.session_state.email}"
)


# =========================================================
# FILE UPLOADER
# =========================================================

files = st.file_uploader(
    "Choose PDF Files",
    type=["pdf"],
    accept_multiple_files=True
)


# =========================================================
# SHOW PREVIOUSLY UPLOADED FILES
# =========================================================

if st.session_state.get("uploaded_file_names"):

    st.subheader("Uploaded Files")

    for file_name in st.session_state.uploaded_file_names:
        st.write(f"📄 {file_name}")


# =========================================================
# UPLOAD BUTTON
# =========================================================

if st.button("Upload"):

    if not files:

        st.warning("Please select at least one PDF.")

    else:

        successful_files = []

        for file in files:

            try:

                response = upload_pdf(file)

                if response.status_code == 200:

                    successful_files.append(file.name)

                else:

                    st.error(
                        f"Failed to upload {file.name}"
                    )

            except Exception as e:

                st.error(
                    f"Error uploading {file.name}: {e}"
                )


        # =================================================
        # SAVE FILES IN SESSION STATE
        # =================================================

        if successful_files:

            # Existing files + new files
            existing_files = st.session_state.get(
                "uploaded_file_names",
                []
            )

            for file_name in successful_files:

                if file_name not in existing_files:
                    existing_files.append(file_name)

            st.session_state.uploaded_file_names = (
                existing_files
            )

            st.success(
                "Uploaded Successfully"
            )

            # Refresh page
            st.rerun()