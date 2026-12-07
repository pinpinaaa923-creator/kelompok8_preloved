import base64
import os
import sys
import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from auth_manager import AuthManager
from database.db_manager import DatabaseManager
from scraper.api_client import PrelovedMobileClient
from scraper.parser import PrelovedParser

st.set_page_config(
    page_title="Preloved Data Scraper - Kelompok 8",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_custom_styling():
    base_dir = os.path.dirname(__file__)
    bg_path = None
    mime_type = "image/jpeg"

    for ext, mime in [("jpg", "image/jpeg"), ("jpeg", "image/jpeg"), ("png", "image/png")]:
        candidate = os.path.join(base_dir, f"bg.{ext}")
        if os.path.exists(candidate):
            bg_path = candidate
            mime_type = mime
            break

    if bg_path:
        with open(bg_path, "rb") as img_file:
            encoded = base64.b64encode(img_file.read()).decode()
        bg_css = f"""
        [data-testid="stAppViewContainer"] {{
            background-image: linear-gradient(rgba(15, 23, 42, 0.82), rgba(15, 23, 42, 0.88)),
                              url("data:{mime_type};base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        """
    else:
        bg_css = """
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
        }
        """

    st.markdown(
        f"""
        <style>
        {bg_css}
        [data-testid="stSidebar"] {{
            background-color: rgba(11, 17, 32, 0.92);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }}
        [data-testid="stHeader"] {{
            background-color: rgba(0, 0, 0, 0);
        }}
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 2rem;
        }}
        div[data-testid="stMetric"] {{
            background-color: rgba(30, 41, 59, 0.82);
            border: 1px solid rgba(255, 255, 255, 0.15);
            padding: 14px 18px;
            border-radius: 8px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


apply_custom_styling()
auth = AuthManager()
db = DatabaseManager()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_info = None


def format_rupiah(angka: float) -> str:
    return f"Rp {int(angka):,}".replace(",", ".")


def render_login_page():
    st.markdown("<br><br>", unsafe_allow_html=True)
    _, col_center, _ = st.columns([1.2, 1, 1.2])

    with col_center:
        st.subheader("Akses Dashboard")
        st.caption("Tools Scraping Mobile API Preloved — Kelompok 8")

        tab_login, tab_register = st.tabs(["Login", "Daftar Akun Baru"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Masuk", type="primary", use_container_width=True)

                if submitted:
                    user = auth.verify_login(username, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user_info = user
                        st.rerun()
                    else:
                        st.error("Username atau password salah.")

            st.caption("Akun demo: `admin` / `kelompok8`")

        with tab_register:
            with st.form("register_form", clear_on_submit=True):
                reg_name = st.text_input("Nama Lengkap", placeholder="Contoh: Ghani Iqbal")
                reg_user = st.text_input("Username Baru", placeholder="Minimal 3 karakter")
                reg_pass = st.text_input("Password Baru", type="password", placeholder="Minimal 4 karakter")
                reg_submit = st.form_submit_button("Buat Akun", type="primary", use_container_width=True)

                if reg_submit:
                    success, message = auth.register_user(reg_name, reg_user, reg_pass)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)


def render_dashboard():
    user = st.session_state.user_info

    with st.sidebar:
        st.markdown(f"**{user['full_name']}**")
        st.caption(f"Username: `{user['username']}` | Role: {user['role']}")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_info = None
            st.rerun()

        st.divider()
        st.markdown("**Pengaturan Scraper**")
        keyword = st.text_input("Kata kunci produk", value="jersey")
        limit = st.slider("Item per halaman", min_value=10, max_value=40, value=20, step=10)
        max_pages = st.slider("Jumlah halaman", min_value=1, max_value=5, value=2)
        fetch_detail = st.checkbox("Ambil deskripsi lengkap", value=False)

        if st.button("Ambil Data", type="primary", use_container_width=True):
            if not keyword.strip():
                st.warning("Isi kata kunci terlebih dahulu.")
            else:
                with st.spinner(f"Mengambil data '{keyword}'..."):
                    client = PrelovedMobileClient()
                    raw_data = client.fetch_products(
                        query=keyword.strip(), limit=limit, max_pages=max_pages
                    )

                    if raw_data:
                        df_parsed = PrelovedParser.parse_products(
                            raw_data,
                            keyword=keyword.strip(),
                            client=client,
                            fetch_detail=fetch_detail,
                        )
                        saved = db.save_products(df_parsed)
                        st.success(f"{saved} data berhasil disimpan.")
                        st.rerun()
                    else:
                        st.warning("Data tidak ditemukan atau request dibatasi.")

        st.divider()
        if st.button("Reset Database", use_container_width=True):
            db.clear_products()
            st.rerun()

    st.title("Monitoring Data Produk Preloved")
    st.caption("Sumber: Mobile API (`preloved.co.id/web-api/product`) | Penyimpanan: SQLite")

    df = db.load_all_products()

    if df.empty:
        st.info("Belum ada data tersimpan. Jalankan pengambilan data melalui menu di sebelah kiri.")
        return

    col_f1, col_f2, col_f3 = st.columns([1, 1, 1.5])
    with col_f1:
        keywords = ["Semua"] + sorted(df["search_keyword"].dropna().unique().tolist())
        selected_kw = st.selectbox("Kata kunci scraping", keywords)
    with col_f2:
        conditions = ["Semua"] + sorted(df["condition"].dropna().unique().tolist())
        selected_cond = st.selectbox("Kondisi barang", conditions)
    with col_f3:
        search_title = st.text_input("Cari nama produk", placeholder="Filter judul...")

    filtered_df = df.copy()
    if selected_kw != "Semua":
        filtered_df = filtered_df[filtered_df["search_keyword"] == selected_kw]
    if selected_cond != "Semua":
        filtered_df = filtered_df[filtered_df["condition"] == selected_cond]
    if search_title.strip():
        filtered_df = filtered_df[
            filtered_df["title"].str.contains(search_title.strip(), case=False, na=False)
        ]

    if filtered_df.empty:
        st.warning("Tidak ada data yang sesuai dengan filter.")
        return

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Produk", f"{len(filtered_df):,} item")
    m2.metric("Rata-rata Harga", format_rupiah(filtered_df["price"].mean()))
    m3.metric("Harga Tertinggi", format_rupiah(filtered_df["price"].max()))
    m4.metric("Penjual", f"{filtered_df['seller_id'].nunique():,} akun")

    st.markdown("<br>", unsafe_allow_html=True)

    tab_chart, tab_gallery, tab_table = st.tabs(
        ["Ringkasan Grafik", "Katalog Produk", "Data Tabel"]
    )

    with tab_chart:
        c1, c2 = st.columns(2)
        with c1:
            fig_cond = px.pie(
                filtered_df,
                names="condition",
                title="Distribusi Kondisi Barang",
                hole=0.4,
                color_discrete_sequence=["#2B5B84", "#4A90E2", "#7FB3D5", "#A9CCE3", "#D4E6F1"],
            )
            fig_cond.update_layout(
                margin=dict(t=40, b=20, l=10, r=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_cond, use_container_width=True)

        with c2:
            fig_price = px.histogram(
                filtered_df,
                x="price",
                nbins=20,
                title="Sebaran Harga Produk (Rp)",
                labels={"price": "Harga (Rp)", "count": "Jumlah"},
                color_discrete_sequence=["#4A90E2"],
            )
            fig_price.update_layout(
                margin=dict(t=40, b=20, l=10, r=10),
                bargap=0.08,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_price, use_container_width=True)

        top_cat = filtered_df["categories"].value_counts().head(8).reset_index()
        top_cat.columns = ["Kategori", "Jumlah"]
        fig_cat = px.bar(
            top_cat,
            x="Jumlah",
            y="Kategori",
            orientation="h",
            title="Kategori Terbanyak",
            color_discrete_sequence=["#5B9BD5"],
        )
        fig_cat.update_layout(
            yaxis={"categoryorder": "total ascending"},
            margin=dict(t=40, b=20, l=10, r=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    with tab_gallery:
        gallery_df = filtered_df.head(24).reset_index(drop=True)
        for row_idx in range(0, len(gallery_df), 4):
            cols = st.columns(4)
            for col_idx in range(4):
                idx = row_idx + col_idx
                if idx < len(gallery_df):
                    item = gallery_df.iloc[idx]
                    with cols[col_idx]:
                        with st.container(border=True):
                            if item["thumbnail_url"]:
                                st.image(item["thumbnail_url"], use_container_width=True)
                            st.caption(f"{item['condition']} | Size {item['size']}")
                            title_short = (
                                item["title"][:38] + "..."
                                if len(item["title"]) > 38
                                else item["title"]
                            )
                            st.markdown(f"**{title_short}**")
                            st.markdown(f"**{format_rupiah(item['price'])}**")
                            st.caption(f"{item['like_count']} likes • ID {item['product_id']}")
                            st.link_button(
                                "Buka Produk",
                                item["product_url"],
                                use_container_width=True,
                            )

    with tab_table:
        st.dataframe(
            filtered_df[
                [
                    "thumbnail_url",
                    "product_id",
                    "seller_id",
                    "title",
                    "price",
                    "condition",
                    "size",
                    "categories",
                    "like_count",
                    "created_at",
                    "description",
                    "product_url",
                ]
            ],
            column_config={
                "thumbnail_url": st.column_config.ImageColumn("Foto", width="small"),
                "product_id": "ID Produk",
                "seller_id": "ID Penjual",
                "title": "Nama Produk",
                "price": st.column_config.NumberColumn("Harga", format="Rp %d"),
                "condition": "Kondisi",
                "size": "Ukuran",
                "categories": "Kategori",
                "like_count": "Likes",
                "created_at": "Tanggal Upload",
                "description": "Deskripsi",
                "product_url": st.column_config.LinkColumn("URL"),
            },
            use_container_width=True,
            hide_index=True,
        )

        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Unduh CSV",
            data=csv_data,
            file_name="hasil_scraping_preloved_kelompok8.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    if st.session_state.logged_in:
        render_dashboard()
    else:
        render_login_page()
