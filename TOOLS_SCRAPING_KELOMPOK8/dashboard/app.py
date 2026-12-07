import os
import sys
import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db_manager import DatabaseManager
from scraper.api_client import PrelovedMobileClient
from scraper.parser import PrelovedParser

st.set_page_config(
    page_title="Preloved Analytics - Kelompok 8",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS dengan palet warna colorful (Vibrant Gradient & Multi-Accent Cards)
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(120deg, #FF416C 0%, #FF4B2B 35%, #8E2DE2 75%, #4A00E0 100%);
        padding: 1.6rem 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 25px rgba(142, 45, 226, 0.35);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.95rem;
        font-weight: 800;
        letter-spacing: -0.3px;
    }
    .main-header p {
        margin: 0.35rem 0 0 0;
        opacity: 0.95;
        font-size: 0.95rem;
    }

    /* 4 Kartu KPI dengan warna aksen berbeda */
    .kpi-card-1 {
        background: linear-gradient(135deg, rgba(255, 65, 108, 0.16), rgba(255, 75, 43, 0.08));
        border: 1px solid rgba(255, 65, 108, 0.35);
        border-left: 5px solid #FF416C;
        border-radius: 12px;
        padding: 1rem 1.2rem;
    }
    .kpi-card-2 {
        background: linear-gradient(135deg, rgba(0, 210, 255, 0.16), rgba(58, 123, 213, 0.08));
        border: 1px solid rgba(0, 210, 255, 0.35);
        border-left: 5px solid #00D2FF;
        border-radius: 12px;
        padding: 1rem 1.2rem;
    }
    .kpi-card-3 {
        background: linear-gradient(135deg, rgba(17, 153, 142, 0.16), rgba(56, 239, 125, 0.08));
        border: 1px solid rgba(56, 239, 125, 0.35);
        border-left: 5px solid #38EF7D;
        border-radius: 12px;
        padding: 1rem 1.2rem;
    }
    .kpi-card-4 {
        background: linear-gradient(135deg, rgba(247, 151, 30, 0.18), rgba(255, 210, 0, 0.08));
        border: 1px solid rgba(255, 210, 0, 0.35);
        border-left: 5px solid #FFD200;
        border-radius: 12px;
        padding: 1rem 1.2rem;
    }
    .kpi-label {
        font-size: 0.8rem;
        font-weight: 700;
        color: #E0E0E0;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }
    .kpi-value {
        font-size: 1.55rem;
        font-weight: 800;
        margin-top: 0.25rem;
    }
    .kpi-sub-1 { font-size: 0.78rem; color: #FF758C; margin-top: 0.2rem; font-weight: 600; }
    .kpi-sub-2 { font-size: 0.78rem; color: #4FACFE; margin-top: 0.2rem; font-weight: 600; }
    .kpi-sub-3 { font-size: 0.78rem; color: #43E97B; margin-top: 0.2rem; font-weight: 600; }
    .kpi-sub-4 { font-size: 0.78rem; color: #F9D423; margin-top: 0.2rem; font-weight: 600; }

    /* Badge & Katalog */
    .badge-cond {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 700;
        background: linear-gradient(90deg, #FF416C, #8E2DE2);
        color: #FFFFFF;
        margin-bottom: 6px;
    }
    .price-tag {
        font-size: 1.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #00F2FE, #4FACFE);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0.2rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

db = DatabaseManager()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_info = None


def format_rupiah(angka: float) -> str:
    return f"Rp {int(angka):,}".replace(",", ".")


def render_login_page():
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.15, 1])

    with col2:
        st.markdown(
            """
            <div class="main-header" style="text-align: center;">
                <h1>🛍️ Preloved Scraper Hub</h1>
                <p>Sistem Pengumpulan & Analitik Data Mobile API — Kelompok 8</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("login_form"):
            st.subheader("✨ Masuk ke Dashboard")
            username = st.text_input("Username", placeholder="Masukkan username")
            password = st.text_input(
                "Password", type="password", placeholder="Masukkan password"
            )
            submit = st.form_submit_button(
                "🚀 Masuk Sekarang", type="primary", use_container_width=True
            )

            if submit:
                user = db.verify_login(username, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_info = user
                    st.rerun()
                else:
                    st.error("Username atau password tidak sesuai.")

        with st.expander("🔑 Lihat Akun Demo"):
            st.markdown(
                "- **Admin Kelompok:** `admin` / `kelompok8`\n"
                "- **Dosen / Reviewer:** `dosen` / `dosen123`"
            )


def render_dashboard():
    user = st.session_state.user_info

    # --- SIDEBAR KONTROL SCRAPER ---
    with st.sidebar:
        st.markdown(f"### 👋 Halo, {user['full_name']}")
        st.caption(f"Status: 🟢 Aktif (`{user['role'].upper()}`)")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_info = None
            st.rerun()

        st.divider()
        st.subheader("🎨 Kontrol Mobile Scraper")
        keyword = st.text_input(
            "Kata Kunci Pencarian",
            value="jersey",
            placeholder="Contoh: jersey, celana, sepatu, tas",
        )
        limit = st.slider("Item per Halaman", min_value=10, max_value=40, value=20, step=10)
        max_pages = st.slider("Jumlah Halaman", min_value=1, max_value=5, value=2)
        fetch_detail = st.checkbox(
            "Ambil Deskripsi Lengkap Produk",
            value=False,
            help="Mengambil detail deskripsi tiap produk (membutuhkan waktu sedikit lebih lama)",
        )

        if st.button("⚡ Mulai Scraping Sekarang", type="primary", use_container_width=True):
            if not keyword.strip():
                st.warning("Masukkan kata kunci pencarian terlebih dahulu.")
            else:
                with st.spinner(f"Menarik data dari Mobile API Preloved untuk '{keyword}'..."):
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
                        saved_count = db.save_products(df_parsed)
                        st.success(f"Berhasil menyimpan {saved_count} produk ke database!")
                        st.rerun()
                    else:
                        st.warning("Data tidak ditemukan atau permintaan dibatasi.")

        st.divider()
        with st.expander("⚠️ Pengaturan Database"):
            if st.button("🗑️ Kosongkan Semua Data", use_container_width=True):
                db.clear_products()
                st.rerun()

    # --- HEADER UTAMA ---
    st.markdown(
        """
        <div class="main-header">
            <h1>🛍️ Dashboard Analitik Produk Preloved</h1>
            <p>Endpoint: Mobile API (preloved.co.id/web-api/product) • Storage: SQLite • Kelompok 8</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df = db.load_all_products()

    if df.empty:
        st.info(
            "📭 **Database masih kosong.** Gunakan panel **Kontrol Mobile Scraper** di sebelah kiri untuk mulai mengambil data produk."
        )
        return

    # --- FILTER BAR ---
    with st.container():
        f1, f2, f3 = st.columns([1.2, 1.2, 1.6])
        with f1:
            keywords = ["Semua Kata Kunci"] + sorted(
                df["search_keyword"].dropna().unique().tolist()
            )
            selected_kw = st.selectbox("🔍 Filter Kata Kunci", keywords)
        with f2:
            conditions = ["Semua Kondisi"] + sorted(
                df["condition"].dropna().unique().tolist()
            )
            selected_cond = st.selectbox("🏷️ Filter Kondisi", conditions)
        with f3:
            search_title = st.text_input(
                "🔎 Cari Judul Produk", placeholder="Ketik nama barang..."
            )

    filtered_df = df.copy()
    if selected_kw != "Semua Kata Kunci":
        filtered_df = filtered_df[filtered_df["search_keyword"] == selected_kw]
    if selected_cond != "Semua Kondisi":
        filtered_df = filtered_df[filtered_df["condition"] == selected_cond]
    if search_title.strip():
        filtered_df = filtered_df[
            filtered_df["title"].str.contains(search_title.strip(), case=False, na=False)
        ]

    if filtered_df.empty:
        st.warning("Tidak ada produk yang cocok dengan filter pencarian Anda.")
        return

    # --- 4 KARTU KPI METRIK BERWARNA-WARNI ---
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-card-1">
                <div class="kpi-label">📦 Total Produk</div>
                <div class="kpi-value">{len(filtered_df):,} Item</div>
                <div class="kpi-sub-1">Tersimpan di SQLite</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        avg_price = filtered_df["price"].mean()
        median_price = filtered_df["price"].median()
        st.markdown(
            f"""
            <div class="kpi-card-2">
                <div class="kpi-label">💰 Rata-rata Harga</div>
                <div class="kpi-value">{format_rupiah(avg_price)}</div>
                <div class="kpi-sub-2">Median: {format_rupiah(median_price)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        min_price = filtered_df["price"].min()
        max_price = filtered_df["price"].max()
        st.markdown(
            f"""
            <div class="kpi-card-3">
                <div class="kpi-label">💎 Harga Termahal</div>
                <div class="kpi-value">{format_rupiah(max_price)}</div>
                <div class="kpi-sub-3">Termurah: {format_rupiah(min_price)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        total_sellers = filtered_df["seller_id"].nunique()
        total_likes = int(filtered_df["like_count"].sum())
        st.markdown(
            f"""
            <div class="kpi-card-4">
                <div class="kpi-label">🏪 Total Penjual Unik</div>
                <div class="kpi-value">{total_sellers:,} Seller</div>
                <div class="kpi-sub-4">❤️ Total {total_likes:,} Likes</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # --- TAB NAVIGASI UTAMA ---
    tab_chart, tab_gallery, tab_table = st.tabs(
        ["📊 Visualisasi & Analitik", "🖼️ Galeri Katalog Produk", "📋 Tabel Data & Export"]
    )

    # TAB 1: GRAFIK ANALITIK COLORFUL
    with tab_chart:
        g1, g2 = st.columns(2)
        with g1:
            fig_cond = px.pie(
                filtered_df,
                names="condition",
                title="Proporsi Kondisi Barang",
                hole=0.45,
                color_discrete_sequence=px.colors.qualitative.Vivid,
            )
            fig_cond.update_traces(textposition="inside", textinfo="percent+label")
            fig_cond.update_layout(margin=dict(t=45, b=20, l=20, r=20))
            st.plotly_chart(fig_cond, use_container_width=True)

        with g2:
            fig_price = px.histogram(
                filtered_df,
                x="price",
                color="condition",
                nbins=20,
                title="Sebaran Harga Produk Berdasarkan Kondisi (Rp)",
                labels={"price": "Harga (Rp)", "count": "Jumlah Produk", "condition": "Kondisi"},
                color_discrete_sequence=px.colors.qualitative.Bold,
            )
            fig_price.update_layout(margin=dict(t=45, b=20, l=20, r=20))
            st.plotly_chart(fig_price, use_container_width=True)

        # Grafik Top Kategori dengan gradasi warna pelangi Turbo
        top_cat = (
            filtered_df["categories"]
            .value_counts()
            .head(8)
            .reset_index()
        )
        top_cat.columns = ["Kategori", "Jumlah"]
        fig_cat = px.bar(
            top_cat,
            x="Jumlah",
            y="Kategori",
            orientation="h",
            title="🌈 Top Kategori Produk Terbanyak",
            color="Jumlah",
            color_continuous_scale="Turbo",
        )
        fig_cat.update_layout(
            yaxis={"categoryorder": "total ascending"},
            margin=dict(t=45, b=20, l=20, r=20),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    # TAB 2: GALERI KATALOG PRODUK (GRID 4 KOLOM)
    with tab_gallery:
        st.caption("Menampilkan hingga 24 produk terbaru dalam tampilan katalog visual.")
        gallery_df = filtered_df.head(24).reset_index(drop=True)

        for row_idx in range(0, len(gallery_df), 4):
            cols = st.columns(4)
            for col_idx in range(4):
                item_idx = row_idx + col_idx
                if item_idx < len(gallery_df):
                    item = gallery_df.iloc[item_idx]
                    with cols[col_idx]:
                        with st.container(border=True):
                            if item["thumbnail_url"]:
                                st.image(item["thumbnail_url"], use_container_width=True)
                            st.markdown(
                                f"<span class='badge-cond'>{item['condition']} • Size {item['size']}</span>",
                                unsafe_allow_html=True,
                            )
                            title_short = (
                                item["title"][:40] + "..."
                                if len(item["title"]) > 40
                                else item["title"]
                            )
                            st.markdown(f"**{title_short}**")
                            st.markdown(
                                f"<div class='price-tag'>{format_rupiah(item['price'])}</div>",
                                unsafe_allow_html=True,
                            )
                            st.caption(f"❤️ {item['like_count']} likes • ID: {item['product_id']}")
                            st.link_button(
                                "Lihat di Preloved ↗",
                                item["product_url"],
                                use_container_width=True,
                            )

    # TAB 3: TABEL DATA & DOWNLOAD CSV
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
                "price": st.column_config.NumberColumn("Harga (Rp)", format="Rp %d"),
                "condition": "Kondisi",
                "size": "Ukuran",
                "categories": "Kategori",
                "like_count": "Likes",
                "created_at": "Tanggal Upload",
                "description": "Deskripsi",
                "product_url": st.column_config.LinkColumn("Link Produk"),
            },
            use_container_width=True,
            hide_index=True,
        )

        col_dl1, col_dl2 = st.columns([1, 3])
        with col_dl1:
            csv_data = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Data (.CSV)",
                data=csv_data,
                file_name="hasil_scraping_preloved_kelompok8.csv",
                mime="text/csv",
                type="primary",
                use_container_width=True,
            )


if __name__ == "__main__":
    if st.session_state.logged_in:
        render_dashboard()
    else:
        render_login_page()
