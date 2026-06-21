import yfinance as yf

def ottieni_tasso_cambio(da_valuta, a_valuta):
    """
    Cerca il tasso di cambio in tempo reale tra due valute.
    Se sono uguali, restituisce 1 (nessuna conversione necessaria).
    """
    if da_valuta == a_valuta or not da_valuta or not a_valuta:
        return 1.0
    
    try:
        # Yahoo Finance usa il formato "EURUSD=X" per i tassi di cambio
        simbolo_cambio = f"{da_valuta}{a_valuta}=X"
        cambio = yf.Ticker(simbolo_cambio)
        tasso = cambio.fast_info.get('lastPrice', 1.0)
        return tasso
    except Exception:
        print(f"⚠️ Impossibile trovare il cambio {da_valuta}/{a_valuta}. Uso 1:1.")
        return 1.0

def scarica_dati_globali(ticker_symbol):
    print(f"\n⏳ Connessione al mercato per {ticker_symbol} in corso...")
    
    try:
        azienda = yf.Ticker(ticker_symbol)
        
        # 1. Trova le valute
        valuta_prezzo = azienda.info.get('currency', 'USD').upper()
        valuta_bilancio = azienda.info.get('financialCurrency', valuta_prezzo).upper()
        
        # 2. Estrazione Dati di Mercato
        prezzo_attuale = azienda.fast_info.get('lastPrice', 0)
        azioni_circolazione = azienda.info.get('sharesOutstanding', 1)
        
        # 3. Estrazione Bilanci
        conto_economico = azienda.financials
        flussi_cassa = azienda.cashflow
        
        utile_netto = conto_economico.loc['Net Income'].iloc[0] if 'Net Income' in conto_economico.index else 0
        ammortamenti = flussi_cassa.loc['Depreciation And Amortization'].iloc[0] if 'Depreciation And Amortization' in flussi_cassa.index else 0
        
        if 'Capital Expenditure' in flussi_cassa.index:
            capex = abs(flussi_cassa.loc['Capital Expenditure'].iloc[0])
        else:
            capex = 0

        # 4. CONVERSIONE VALUTE (La Magia)
        tasso_conv = ottieni_tasso_cambio(valuta_bilancio, valuta_prezzo)
        
        if tasso_conv != 1.0:
            print(f"💱 Conversione in corso: Bilancio in {valuta_bilancio} -> Prezzo in {valuta_prezzo} (Tasso: {tasso_conv:.4f})")
            utile_netto *= tasso_conv
            ammortamenti *= tasso_conv
            capex *= tasso_conv

        # 5. Formattazione in Milioni
        utile_netto_mln = utile_netto / 1_000_000
        ammortamenti_mln = ammortamenti / 1_000_000
        capex_mln = capex / 1_000_000
        azioni_mln = azioni_circolazione / 1_000_000

        print("✅ Dati estratti e allineati con successo!\n")
        return prezzo_attuale, utile_netto_mln, ammortamenti_mln, capex_mln, azioni_mln, valuta_prezzo

    except Exception as e:
        print(f"❌ Errore critico: {e}")
        return None

def calcola_valore_intrinseco():
    print("=" * 60)
    print(" 🌍 AGENTE IA - SCREENER GLOBALE VALUE INVESTING ")
    print("=" * 60)
    
    ticker = input("Inserisci il Ticker (es. AAPL, SONY, RACE.MI): ").upper()
    
    dati = scarica_dati_globali(ticker)
    if not dati:
        return 
        
    prezzo_attuale, utile_netto, ammortamenti, capex, azioni, valuta = dati
    
    # Calcolo Owner Earnings
    owner_earnings_totale = utile_netto + ammortamenti - capex
    owner_earnings_per_azione = owner_earnings_totale / azioni
    
    print("-" * 60)
    print(f"📊 DATI FINANZIARI (Allineati in Milioni di {valuta}):")
    print(f"Utile Netto:      {utile_netto:,.2f}")
    print(f"Ammortamenti:     {ammortamenti:,.2f}")
    print(f"CapEx:            {capex:,.2f}")
    print(f"Azioni in circ.:  {azioni:,.2f} mln")
    print(f"💰 OWNER EARNINGS PER AZIONE: {owner_earnings_per_azione:.2f} {valuta}")
    print("-" * 60)
    
    print("\n🔮 INSERISCI LE TUE STIME SUL FUTURO:")
    try:
        crescita_anni_1_5 = float(input("Tasso crescita anni 1-5 (%, es. 8): ")) / 100
        crescita_anni_6_10 = float(input("Tasso crescita anni 6-10 (%, es. 4): ")) / 100
        tasso_sconto = float(input("Tasso sconto / Rischio (%, es. 9): ")) / 100
        margine_sicurezza_pct = float(input("Margine di Sicurezza (%, es. 30): ")) / 100
    except ValueError:
        print("Errore inserimento numeri.")
        return

    crescita_perpetua = 0.02 
    
    # DCF Matematica
    flussi_attualizzati = sum([(owner_earnings_per_azione * ((1 + (crescita_anni_1_5 if anno <= 5 else crescita_anni_6_10)) ** anno)) / ((1 + tasso_sconto) ** anno) for anno in range(1, 11)])
    
    flusso_anno_10 = owner_earnings_per_azione * ((1 + crescita_anni_1_5) ** 5) * ((1 + crescita_anni_6_10) ** 5)
    valore_terminale = (flusso_anno_10 * (1 + crescita_perpetua)) / (tasso_sconto - crescita_perpetua)
    valore_terminale_attualizzato = valore_terminale / ((1 + tasso_sconto) ** 10)
    
    valore_intrinseco = flussi_attualizzati + valore_terminale_attualizzato
    prezzo_acquisto_max = valore_intrinseco * (1 - margine_sicurezza_pct)
    
    print("\n" + "=" * 60)
    print(f"🎯 VERDETTO FINALE PER: {ticker} (Valori in {valuta})")
    print("=" * 60)
    print(f"• Prezzo Attuale di Mercato:           {prezzo_attuale:.2f} {valuta}")
    print(f"• VALORE INTRINSECO REALE STIMATO:     {valore_intrinseco:.2f} {valuta}")
    print(f"• PREZZO MAX (con Margine {margine_sicurezza_pct*100:.0f}%):       {prezzo_acquisto_max:.2f} {valuta}")
    print("-" * 60)
    
    if owner_earnings_per_azione <= 0:
        print("🚨 ATTENZIONE: Azienda in perdita di cassa. Modello DCF inefficace.")
    elif prezzo_attuale > valore_intrinseco:
        print("🔴 SOPRAVVALUTATA: Prezzo superiore al valore reale.")
    elif prezzo_attuale <= prezzo_acquisto_max:
        print("🟢 SOTTOVALUTATA: Ottimo affare nel Margine di Sicurezza.")
    else:
        print("🟡 FAIR VALUE: Prezzo onesto, ma niente sconto di protezione.")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    calcola_valore_intrinseco()
