import asyncio
import aiohttp
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

# Gelişmiş DevOps loglama altyapısının yapılandırılması
logging.basicConfig(
    level=logging.INFO,
    format='[% (asctime) s] [% (levelname) s] [% (filename) s:% (lineno) d] ── % (message) s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("CurrencyEngine")
class APIException(Exception):
    """API katmaninda olusan ozel kural disi durumlar icin base class."""
    pass

class ValidationError(Exception):
    """Kullanici girdilerinin dogrulanmasi sirasinda olusan hatalar."""
    pass

class CurrencyCache:
    """Bellek içi (In-Memory) güvenli önbellekleme ve veri tazeliği kontrol katmanı."""
    def __init__(self, ttl_minutes: int = 10):
        self._cache: Dict[str, float] = {}
        self._last_updated: Optional[datetime] = None
        self._ttl: timedelta = timedelta(minutes=ttl_minutes)

    def is_fresh(self) -> bool:
        """Önbellekteki verinin TTL süresini geçip geçmediğini doğrular."""
        if not self._last_updated or not self._cache:
            return False
        return datetime.now() - self._last_updated < self._ttl

    def update(self, rates: Dict[str, float]):
        """Yeni parite verilerini zaman damgası ile belleğe yazar."""
        self._cache = rates
        self._last_updated = datetime.now()
        logger.info(f"Yerel bellek önbelleği yenilendi. TTL: {self._ttl.seconds // 60} dakika.")

    def get_rates(self) -> Dict[str, float]:
        return self._cache


class CurrencyConverterCore:
    """Finansal dönüşüm mantığını ve API entegrasyonunu yöneten çekirdek motor."""
    
    def __init__(self, api_key: str):
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("Kritik Hata: Geçerli bir ExchangeRate-API anahtarı sağlanmadı.")
        
        self.api_key = api_key
        self.base_url = f"https://v6.exchangerate-api.com/v6/{self.api_key}/latest/USD"
        self._cache_manager = CurrencyCache(ttl_minutes=15)

    async def synchronize_rates(self) -> bool:
        """Asenkron HTTP istemcisi kullanarak pariteleri bulut sunucudan çeker."""
        if self._cache_manager.is_fresh():
            logger.info("Veriler güncel. Sunucu ağ isteği atlanarak bellek önbelleği kullanılıyor.")
            return True

        logger.info("Parite matrisi güncelliğini yitirmiş veya bulunamadı. Ağ el sıkışması başlatılıyor...")
        
        # HTTP Kontrat parametreleri ve zaman aşımı sınırları
        timeout_policy = aiohttp.ClientTimeout(total=12)
        
        try:
            async with aiohttp.ClientSession(timeout=timeout_policy) as session:
                async with session.get(self.base_url) as response:
                    
                    if response.status != 200:
                        raw_error = await response.text()
                        raise APIException(f"Sunucu isteği reddetti. HTTP Kod: {response.status} - {raw_error}")
                    
                    payload = await response.json()
                    
                    if payload.get("result") == "success":
                        rates: Dict[str, float] = payload.get("conversion_rates", {})
                        self._cache_manager.update(rates)
                        return True
                    else:
                        error_type = payload.get("error-type", "Bilinmeyen API Hatası")
                        raise APIException(f"Sağlayıcı Hatası: {error_type}")

        except aiohttp.ClientConnectorError:
            logger.critical("Ağ Hatası: API sunucusuna fiziksel bağlantı kurulamadı. İnternet hattınızı kontrol edin.")
        except asyncio.TimeoutError:
            logger.error("Zaman Aşımı: API sunucusu belirlenen süre içinde yanıt vermedi.")
        except APIException as api_err:
            logger.error(f"Sistem API Katman Hatası: {str(api_err)}")
        except Exception as ex:
            logger.critical(f"Beklenmeyen Pipeline Çökmesi: {str(ex)}")
            
        return False

    def convert(self, amount: float, from_code: str, to_code: str) -> Tuple[float, float]:
        """
        Çapraz kur algoritması kullanarak her para birimini USD tabanında işler.
        Dönüşüm tutarı ile birlikte anlık işlem paritesini döner.
        """
        rates = self._cache_manager.get_rates()
        from_code, to_code = from_code.upper().strip(), to_code.upper().strip()

        if from_code not in rates or to_code not in rates:
            raise ValidationError(f"Geçersiz Sembol: [{from_code}] veya [{to_code}] güncel parite matrisinde yok.")

        if amount <= 0:
            raise ValidationError("Değer Hatası: Dönüştürülecek tutar sıfırdan büyük olmalıdır.")

        # Matematiksel Çapraz Kur Hesaplama Motoru
        if from_code == "USD":
            target_rate = rates[to_code]
            return amount * target_rate, target_rate
        else:
            # Önce USD'ye normalize et, sonra hedef para birimine çarp
            amount_in_usd = amount / rates[from_code]
            target_rate = rates[to_code]
            implied_cross_rate = target_rate / rates[from_code]
            return amount_in_usd * target_rate, implied_cross_rate

    def get_supported_tokens(self) -> List[str]:
        """Sistemde aktif olarak işlem gören tüm para birimlerinin kodlarını döner."""
        return list(self._cache_manager.get_rates().keys())


class TerminalUI:
    """Kullanıcı girdi süreçlerini yöneten, veri doğrulama yapan CLI arayüz katmanı."""
    
    def __init__(self, core_engine: CurrencyConverterCore):
        self.engine = core_engine

    def render_header(self):
        print("\n" + "═" * 70)
        print(" 🏦  ENTERPRISE ASYNCHRONOUS QUANT FINANCIAL CONVERTER  🏦 ".center(70, "■"))
        print("═" * 70)

    def display_matrix_summary(self):
        tokens = self.engine.get_supported_tokens()
        from prettytable import PrettyTable
        
        table = PrettyTable()
        table.field_names = ["İşlem Katmanı", "Aktif Parite Çifti Sayısı", "Sistem Durumu"]
        table.add_row(["ExchangeRate-API V6", len(tokens), "ONLINE / SECURE"])
        print(table)
        
        popular = ["USD", "EUR", "GBP", "TRY", "JPY", "CHF"]
        print(f"📌 Örnek Popüler Likit Semboller: {', '.join([t for t in popular if t in tokens])}\n")

    def prompt_user_input(self) -> Tuple[float, str, str]:
        """Kullanıcıdan doğrulanmış ve sanitize edilmiş verileri toplar."""
        tokens = self.engine.get_supported_tokens()
        
        from_curr = input("📤 Kaynak Para Birimi Kodunu Girin (Örn: USD, EUR): ").strip().upper()
        if from_curr not in tokens:
            raise ValidationError(f"Girdi Hatası: '{from_curr}' para birimi sistemi tarafından desteklenmiyor.")

        to_curr = input("📥 Hedef Para Birimi Kodunu Girin (Örn: TRY, GBP): ").strip().upper()
        if to_curr not in tokens:
            raise ValidationError(f"Girdi Hatası: '{to_curr}' para birimi sistemi tarafından desteklenmiyor.")

        raw_amount = input(f"💰 Dönüştürmek İstediğiniz Tutarı Girin [{from_curr}]: ").strip()
        try:
            amount = float(raw_amount)
        except ValueError:
            raise ValidationError("Tip Hatası: Lütfen sayısal veya ondalıklı (nokta ile) bir değer girin.")

        return amount, from_curr, to_curr

    async def execution_loop(self):
        """Uygulamanın ana yaşam döngüsünü (lifecycle) asenkron olarak yürütür."""
        self.render_header()
        
        # İlk senkronizasyon araması
        success = await self.engine.synchronize_rates()
        if not success:
            logger.critical("Finansal veriler sunucudan çekilemedi. Sistem güvenli modda kapatılıyor.")
            return

        while True:
            self.display_matrix_summary()
            try:
                # Veri girişi ve anlık validasyon kontrolü
                amount, from_c, to_c = self.prompt_user_input()
                
                # Her işlem öncesi arka planda verilerin TTL süresi asenkron olarak denetlenir
                await self.engine.synchronize_rates()
                
                # Çekirdek motor üzerinde hesaplama
                result, rate = self.engine.convert(amount, from_c, to_c)

                # Temiz çıktı ekranı tasarımı
                print("\n" + "📊 TRANSACTION RECEIPT " + "─" * 47)
                print(f"  💸 Ham Tutar          : {amount:,.2f} {from_c}")
                print(f"  🚀 Dönüştürülen Tutar : {result:,.2f} {to_c}")
                print(f"  📈 İşlem Paritesi     : 1 {from_c} = {rate:,.5f} {to_c}")
                print("─" * 70 + "\n")

            except ValidationError as v_err:
                print(f"\n❌ [DOĞRULAMA HATASI] ── {str(v_err)}\n")
            except Exception as e:
                print(f"\n❌ [BEKLENMEYEN SİSTEM HATASI] ── {str(e)}\n")

            choice = input("🔄 Yeni bir finansal sorgu yürütmek ister misiniz? (E/H): ").strip().lower()
            if choice != 'e':
                logger.info("Kuantum finans terminali kapatılıyor. Güvenli çıkış yapıldı.")
                break


# ==========================================
# ASYNCHRONOUS DESCRIPTOR LAYER (RUNTIME)
# ==========================================
if __name__ == "__main__":
    # ⚠️ ÜCRETSİZ ALDIĞINIZ API KEY DEĞERİNİ BURAYA YAZIN:
    SECRET_API_TOKEN = "YOUR_API_KEY_HERE"
    
    try:
        # Finansal motor mimarisinin ayağa kaldırılması
        quantum_engine = CurrencyConverterCore(api_key=SECRET_API_TOKEN)
        user_interface = TerminalUI(core_engine=quantum_engine)
        
        # Asyncio Event Loop yapısının başlatılması
        asyncio.run(user_interface.execution_loop())
    except ValueError as val_err:
        logger.critical(str(val_err))