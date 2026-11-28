import type { LearnChapter } from '../learn'

export const LEARN_DISCLAIMER_EN =
  'This is general information about investing principles, not personal investment advice. Consider your own situation when making decisions and ask a professional if needed.'

export const LEARN_CHAPTERS_EN: LearnChapter[] = [
  {
    id: 'basics',
    title: 'Basics',
    icon: 'layers',
    lead: 'What investing is, what it consists of and why time is an investor’s most important ally.',
    sections: [
      {
        title: 'What is investing?',
        blocks: [
          { kind: 'text', text: 'Investing means putting your money to work: you buy an asset that can gain value over time or produce income. The return comes either from a rising price (you buy for €100 and later it is worth €120) or from payouts (for example a dividend or interest).' },
          { kind: 'text', text: 'A bank deposit is safe, but its interest often stays below rising prices, that is, inflation. If prices rise 3% a year and the deposit pays 1%, a year from now the same money buys less than today. The goal of investing is for the purchasing power of your money to grow over the long run.' },
          { kind: 'text', text: 'The price is risk: the value of an investment fluctuates and can fall temporarily or even permanently. That is why people invest money they will not need in the next few years and spread it across many assets.' },
          { kind: 'tip', text: 'Rule of thumb: money you may need in the next 1–3 years (for example an emergency buffer or a home deposit) is better kept in a deposit. Invest money you will not need for at least 5 years.' },
        ],
      },
      {
        title: 'A share: a piece of a company',
        blocks: [
          { kind: 'text', text: 'A share is part ownership of a company. If you buy one Apple share, you own a very small part of Apple. As a shareholder you get part of the company’s profit: either as a dividend or because the company reinvests its profit in growth and the share value rises.' },
          { kind: 'text', text: 'A share price depends on how much investors are willing to pay for the company’s future profits. That is why the price moves every day: news, results, interest rates and market sentiment change expectations. A single company’s share can double in a year, but it can also lose half its value.' },
          { kind: 'text', text: 'The risk of a single stock is high, because everything depends on one company. Even large and well-known firms have gone bankrupt or lost much of their value for years. When you own many different shares, one company’s problems are balanced by the success of others.' },
        ],
      },
      {
        title: 'A bond: a loan you give',
        blocks: [
          { kind: 'text', text: 'A bond is a loan an investor gives to a government or a company. In return you get regular interest (the coupon) and your money back at maturity. For example, a €1,000 five-year bond with 3% interest pays €30 every year and returns €1,000 after five years.' },
          { kind: 'text', text: 'Bonds usually fluctuate less than shares and their return is more predictable, but in the long run the expected return is also lower. In a portfolio their role is to soften stock market falls.' },
          { kind: 'text', text: 'Bonds carry risk too. The borrower may be unable to repay (credit risk), and when market interest rates rise, the price of previously issued lower-interest bonds falls (interest rate risk). Bonds of governments and large companies are generally safer than those of small and weaker borrowers.' },
        ],
      },
      {
        title: 'Fund, ETF and index fund',
        blocks: [
          { kind: 'text', text: 'A fund pools the money of many investors and uses it to buy many different shares or bonds at once. With one fund unit you own a small piece of all of them. That way even a small amount gives you broad diversification that would be very expensive and cumbersome to build yourself with single stocks.' },
          { kind: 'text', text: 'An ETF (exchange traded fund) is a fund that trades on an exchange like a share: the price changes during the day and you can buy it through a broker on any trading day. ETFs usually have low costs.' },
          { kind: 'text', text: 'An index fund does not try to pick the “best” shares; it buys all the shares in an index. An index is a list that describes a market: for example the S&P 500 covers 500 large US companies and the FTSE All-World thousands of companies around the world. An index fund gets the average market return, minus small costs.' },
          { kind: 'text', text: 'Why does this suit a beginner? Research consistently shows that most actively managed funds fall short of their benchmark index after costs over the long run. With a broad index fund you do not have to guess which company will win, because you own them all.' },
          { kind: 'tip', text: 'One broad world stock market ETF (for example VWCE) holds almost 3,800 companies from nearly 50 countries (as of 2026). It is the simplest way to start with broad diversification.' },
        ],
      },
      {
        title: 'Dividends and accumulating vs. distributing funds',
        blocks: [
          { kind: 'text', text: 'A dividend is a part of a company’s profit that it pays to shareholders, usually once a quarter or once a year. Not every company pays a dividend: growing firms often reinvest their profit in the business.' },
          { kind: 'text', text: 'Funds come in two types. A distributing fund (“Dist” in the name) pays the dividends it receives into the investor’s account. An accumulating fund (“Acc” in the name) automatically reinvests the dividends in the fund, so the value of a unit grows.' },
          { kind: 'text', text: 'If you do not need the dividends right now, an accumulating fund is simpler: the money keeps working without you having to do anything. A distributing fund suits you if you want regular income from the investment.' },
        ],
      },
      {
        title: 'Compound interest: why time matters so much',
        blocks: [
          { kind: 'text', text: 'Compound interest means that returns earn returns of their own. If €1,000 grows 6% in a year to €1,060, the next year it is €1,060 that grows. At first the difference is small, but over decades it becomes very large.' },
          {
            kind: 'example',
            title: '€10,000 one-off investment, 6% a year',
            rows: [['After 10 years', '≈ €17,908'], ['After 20 years', '≈ €32,071'], ['After 30 years', '≈ €57,435']],
            note: 'In the second decade the amount grows more than in the first, and in the third even more, although not a single euro is added.',
          },
          {
            kind: 'example',
            title: '€100 a month for 20 years, 6% a year',
            rows: [['Paid in yourself', '€24,000'], ['Value after 20 years', '≈ €46,204'], ['Of which return', '≈ €22,204']],
            note: '6% is an assumption of the example, not a promise. The actual return varies strongly from year to year: there are years of +25% and years of −20%. The calculation ignores costs and taxes.',
          },
          { kind: 'text', text: 'Conclusion: starting early matters more than a large amount. Even a small monthly amount, invested consistently for years, grows into a significant sum.' },
        ],
      },
      {
        title: 'Key terms',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Share', text: 'Part ownership of a company. Returns come from price growth and dividends.' },
              { term: 'Bond', text: 'A loan to a government or company. Returns come from interest.' },
              { term: 'Fund', text: 'A shared pot that invests in many assets at once.' },
              { term: 'ETF', text: 'A fund traded on an exchange that you can buy like a share.' },
              { term: 'Index', text: 'A list describing part of the market (for example the S&P 500, FTSE All-World).' },
              { term: 'Index fund', text: 'A fund that buys all securities in an index and does not try to beat the market.' },
              { term: 'Dividend', text: 'The part of a company’s profit paid to shareholders.' },
              { term: 'Acc / Dist', text: 'An accumulating fund reinvests dividends, a distributing one pays them out.' },
              { term: 'Inflation', text: 'A general rise in prices that reduces the purchasing power of money.' },
              { term: 'Compound interest', text: 'Returns that earn returns of their own. The effect grows with time.' },
              { term: 'Broker', text: 'A company through which securities are bought and held (for example Interactive Brokers).' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'tools', label: 'DCA calculator', text: 'Calculate where regular monthly investing gets you with your amount and period.' },
      { view: 'agent', label: 'Agent model portfolios', text: 'Ready-made allocations with a broad world stock fund and bond fund (Strategy tab).' },
      { view: 'portfolio', label: 'Portfolio', text: 'Record your investments and follow their value.' },
    ],
  },
  {
    id: 'risk',
    title: 'Risk and return',
    icon: 'activity',
    lead: 'Why a higher expected return always means more volatility, how time and diversification reduce risk and how to find the right risk level for you.',
    sections: [
      {
        title: 'What is risk?',
        blocks: [
          { kind: 'text', text: 'In investing, risk mainly means that the outcome is not known in advance. The value of an investment fluctuates: in some years it rises strongly, in others it falls. This fluctuation is called volatility. The higher the volatility, the wider the range the value may be in at any point.' },
          { kind: 'text', text: 'It is important to distinguish a temporary fall from a permanent loss. If a broad world stock fund falls 30%, that is a temporary fall: the fund still holds thousands of profitable companies, and historically the market has recovered from such falls. A permanent loss happens when a company goes bankrupt or when an investor sells in panic during a fall and never buys back.' },
          { kind: 'tip', text: 'For a beginner, the biggest risk is often not the market itself but their own reaction: selling at the bottom of a fall and buying at the top.' },
        ],
      },
      {
        title: 'Risk and expected return go together',
        blocks: [
          { kind: 'text', text: 'Investors demand a higher expected reward for taking more risk. That is why asset classes have a clear order: a deposit is the safest but pays the least; bonds fluctuate moderately and pay moderately; shares fluctuate the most but have delivered the highest return over the long run.' },
          { kind: 'text', text: 'There is no high return without risk. If someone promises a certain and high return, that is a warning sign: either the risk is hidden or it is a scam.' },
          {
            kind: 'example',
            title: 'Two big falls of the US stock market (S&P 500 index)',
            rows: [['2007–2009 financial crisis', 'about −57%'], ['From the bottom back to the previous peak', 'about 4 years'], ['2020 COVID crisis', 'about −34% in a month'], ['From the bottom back to the previous peak', 'about 5 months']],
            note: 'Falls are an unavoidable part of the stock market. Those who did not sell during the falls got the full recovery. The speed of recovery is different every time and not known in advance.',
          },
        ],
      },
      {
        title: 'Investment horizon: time reduces risk',
        blocks: [
          { kind: 'text', text: 'Over a single year, the stock market can be far up or far down. The longer the period, the more the good and bad years balance each other out. Historically, every 20-year period of the broad US stock market (including dividends) has ended positive, even though they included very difficult years. That is no guarantee for the future, but it shows why stocks suit long-term money.' },
          { kind: 'text', text: 'So the right risk level depends on when you will need the money. If you need it in three years, a big fall may hit at exactly the wrong moment and there is no time to recover. If you need it in 25 years, temporary falls matter much less.' },
          {
            kind: 'example',
            title: 'General guide: horizon and share of stocks',
            rows: [['Under 3 years', 'mostly a deposit, few or no stocks'], ['3–7 years', 'stocks and bonds roughly half and half'], ['Over 7 years', 'mostly stocks'], ['Over 15 years', 'stocks can be 80–100%']],
            note: 'This is a starting point, not a rule. The final allocation also depends on how well you tolerate volatility.',
          },
        ],
      },
      {
        title: 'Diversification: don’t put all your eggs in one basket',
        blocks: [
          { kind: 'text', text: 'Diversification means spreading money across many different investments. If one does badly, you do not lose everything. You can diversify on several levels:' },
          { kind: 'text', text: 'Across companies: one share can lose 80%, but in a fund of a thousand companies the effect of one is negligible. Across sectors: technology, health care, banking and energy often move differently. Across countries: an economic crisis in one country does not hit the whole world equally. Across asset classes: bonds are often more stable when stock markets fall.' },
          { kind: 'text', text: 'A broad world stock ETF gives you the first three levels at once. You get the fourth by adding a bond fund. That is why the agent’s model portfolios consist of exactly two funds.' },
          { kind: 'tip', text: 'Buying many different funds does not automatically mean better diversification. Five US large-cap funds often hold the same shares. What matters is what the funds contain, not how many there are.' },
        ],
      },
      {
        title: 'Currency risk',
        blocks: [
          { kind: 'text', text: 'If your expenses are in euros but the investment is in another currency, the exchange rate also affects the result. A US share can rise in dollars, but if the dollar weakens against the euro at the same time, the result in euros is smaller.' },
          {
            kind: 'example',
            title: 'A US share from a euro investor’s point of view',
            rows: [['Share price in dollars', '+10%'], ['Dollar against the euro', '−10%'], ['Result in euros', 'about −1%']],
            note: 'The exchange rate effect can also be positive: if the dollar strengthens, the result in euros grows.',
          },
          { kind: 'text', text: 'Even a world stock fund traded in euros (for example VWCE on Xetra) holds companies in dollars, yen and other currencies, so currency risk is built in. For stocks this is considered acceptable over the long run, because exchange rates tend to even out. For bonds, currency swings are large compared with their low return, so euro-hedged bond funds are often used, for example VAGF.' },
        ],
      },
      {
        title: 'Risk tolerance: how much volatility can you take?',
        blocks: [
          { kind: 'text', text: 'Risk tolerance has two sides. Risk capacity shows how much loss you can bear financially: whether you have a stable income, a buffer for unexpected costs and a long horizon. Risk willingness shows how much volatility you can tolerate emotionally without making decisions in panic.' },
          { kind: 'text', text: 'It helps to think in euros rather than percentages. Imagine you have invested for years and the portfolio falls within a few months. Would you calmly keep investing every month, or would you want to sell everything?' },
          {
            kind: 'example',
            title: '€10,000 portfolio, the stock market falls 30%',
            rows: [['100% stocks', 'about −€3,000'], ['60% stocks, 40% bonds', 'about −€1,800'], ['40% stocks, 60% bonds', 'about −€1,200']],
            note: 'The calculation assumes bonds stay flat at the same time. In reality they may rise slightly or also fall.',
          },
          { kind: 'text', text: 'The best allocation is the one you stick to in bad times too. A slightly lower-risk portfolio that you hold consistently usually gives a better result than an aggressive portfolio you sell during the first big fall.' },
        ],
      },
      {
        title: 'Key terms',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Volatility', text: 'The size of the fluctuations in an investment’s value.' },
              { term: 'Drawdown', text: 'How far the value has fallen from its peak.' },
              { term: 'Asset class', text: 'A group of similar investments: stocks, bonds, deposits, real estate.' },
              { term: 'Diversification', text: 'Spreading money across many different investments.' },
              { term: 'Investment horizon', text: 'The time until you will need the money.' },
              { term: 'Currency risk', text: 'The effect of the exchange rate on the result when the investment is in another currency.' },
              { term: 'Hedging', text: 'A fund uses transactions that reduce the effect of the exchange rate.' },
              { term: 'Risk capacity', text: 'How much loss you can bear financially.' },
              { term: 'Risk willingness', text: 'How much volatility you can tolerate emotionally.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agent AI suggestion', text: 'The questionnaire on horizon, risk 1–5 and bonds gives you a suitable allocation proposal (Strategy tab).' },
      { view: 'sectors', label: 'Sectors', text: 'See how different sectors move differently at the same time.' },
      { view: 'portfolio', label: 'Portfolio', text: 'Check how diversified your current portfolio is.' },
    ],
  },
  {
    id: 'start',
    title: 'Getting started',
    icon: 'flag',
    lead: 'Step by step: what to sort out before the first purchase, how to choose an allocation, how to invest regularly and how to maintain the portfolio over time.',
    sections: [
      {
        title: '1. Sort out your finances',
        blocks: [
          { kind: 'text', text: 'Before investing, check two things. First, high-interest debt: the interest on credit cards, buy-now-pay-later and payday loans is often 15–30% a year. Paying it off is a certain “return” that no investment reliably gives. A mortgage is a different matter: its interest is lower and many people invest while repaying it.' },
          { kind: 'text', text: 'Second, a buffer for unexpected costs: money that covers about 3–6 months of living costs and is quickly available, for example in a deposit. The buffer means a broken car or a lost job does not force you to sell investments just when the market is down.' },
          { kind: 'tip', text: 'Once the buffer is in place and expensive debts are paid, you can start investing even with a small amount. You do not have to wait until you have saved “enough”.' },
        ],
      },
      {
        title: '2. Set a goal and a horizon',
        blocks: [
          { kind: 'text', text: 'Answer three questions: what is this money for (retirement, a home deposit, children’s education or simply growing wealth), when will you need it, and how much can you set aside each month.' },
          { kind: 'text', text: 'Different goals can have different allocations. Retirement money you need in 25 years can be almost entirely in stocks. Money you need in 4 years to buy a flat should be invested much more cautiously. If you have several goals, it is easier to keep and track them separately.' },
        ],
      },
      {
        title: '3. Choose an asset allocation',
        blocks: [
          { kind: 'text', text: 'The asset allocation, that is how much is in stocks and how much in bonds, affects the result more than which specific fund you choose. The horizon and risk tolerance described in the previous chapter give a starting point.' },
          {
            kind: 'example',
            title: 'Simple allocations with two funds',
            rows: [['Conservative', '40% stocks · 60% bonds'], ['Balanced', '60% stocks · 40% bonds'], ['Growth', '90% stocks · 10% bonds'], ['Stocks only', '100% stocks']],
            note: 'These are the same allocations as the agent’s model portfolios: stocks VWCE (whole world), bonds VAGF (world bonds, euro-hedged).',
          },
          { kind: 'text', text: 'A simple allocation with two broad funds is fully sufficient for a beginner and for many people in the longer run too. A more complex portfolio is not automatically better: every extra fund means more decisions, more tracking and often more overlap.' },
        ],
      },
      {
        title: '4. Invest regularly',
        blocks: [
          { kind: 'text', text: 'Regular investing (dollar-cost averaging, DCA) means investing a fixed amount at a fixed time, for example every month on payday, regardless of what the market does. That way you never have to decide whether now is a “good moment”.' },
          { kind: 'text', text: 'Because the amount is always the same, you buy more units when the price is low and fewer when it is high. As a result your average purchase price ends up slightly lower than the simple average of the prices.' },
          {
            kind: 'example',
            title: '€100 a month, the fund price fluctuates',
            rows: [['Month 1, price €10', '10 units'], ['Month 2, price €8', '12.5 units'], ['Month 3, price €12.50', '8 units'], ['Total €300', '30.5 units'], ['Your average price', '≈ €9.84'], ['Average of the prices', '≈ €10.17']],
          },
          { kind: 'text', text: 'If you have a larger amount at once (for example an inheritance or a bonus), investing it all at once has historically given a better result in most cases, because the market has spent more time rising than falling. Still, spreading the amount over a few months is perfectly reasonable if it helps you sleep well and stick to the decision.' },
          { kind: 'tip', text: 'Automate: a standing order to the broker account on payday and a purchase right after. The fewer decisions you have to make every month, the smaller the temptation to time the market.' },
        ],
      },
      {
        title: '5. Choose a broker and make the first purchase',
        blocks: [
          { kind: 'text', text: 'A broker is the company through which you buy and hold securities. When choosing, check that the broker is supervised by a financial regulator, that fees (trading fee, custody fee, currency exchange) are low and that it offers the funds you want to buy. EU retail investors can buy UCITS funds, not US-registered ETFs (more on this in the chapter “European investor”).' },
          { kind: 'text', text: 'The most reliable way to find a fund is by its ISIN code. It is a 12-character international code unique to each security. For example, the code of VWCE is IE00BK5BQT80. One fund can have several tickers on different exchanges, but there is only one ISIN.' },
          { kind: 'text', text: 'Order type: a market order buys immediately at the best current price, a limit order only if the price is within the limit you set. A limit order protects you from an unexpected price, especially for funds with lower trading volume and at the market open. The agent always uses a limit order.' },
          {
            kind: 'steps',
            title: 'The first purchase step by step',
            items: ['Transfer money to the broker account', 'Search for the fund by ISIN', 'Choose the exchange and currency (for example Xetra, EUR)', 'Choose a limit order, price slightly above the last price', 'Enter the quantity and check the amount', 'Confirm and check whether the order was filled'],
            note: 'Buy during exchange hours. Xetra is open on weekdays 9:00–17:30 German time.',
          },
        ],
      },
      {
        title: '6. Keep the allocation: rebalancing',
        blocks: [
          { kind: 'text', text: 'Over time the portfolio allocation drifts away from the target, because stocks and bonds grow at different speeds. If stocks rise strongly, the portfolio quietly becomes riskier than you originally planned.' },
          {
            kind: 'example',
            title: '€10,000 portfolio, target 60/40',
            rows: [['Start', '€6,000 stocks · €4,000 bonds'], ['Stocks +20%, bonds 0%', '€7,200 · €4,000'], ['New allocation', '≈ 64% · 36%']],
            note: 'To restore the target allocation, the next contributions should go to bonds until the allocation is 60/40 again.',
          },
          { kind: 'text', text: 'There are two ways to rebalance. The simpler one is to direct new money to the part that is below its target. That way you do not have to sell anything. The other is to sell once a year whatever is overweight and buy whatever is underweight. The agent’s strategy does the first: every proposal buys whatever is furthest below its target.' },
          { kind: 'tip', text: 'Rebalancing naturally makes you buy low and sell high, because you buy what has risen less.' },
        ],
      },
      {
        title: 'Key terms',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Buffer', text: '3–6 months of living costs in a quickly accessible place.' },
              { term: 'Asset allocation', text: 'How money is split between stocks, bonds and other assets.' },
              { term: 'DCA', text: 'Regular investing of a fixed amount at a fixed time.' },
              { term: 'ISIN', text: 'The unique 12-character code of a security (for example IE00BK5BQT80).' },
              { term: 'Ticker', text: 'The short name used on an exchange (for example VWCE). Can differ between exchanges.' },
              { term: 'Market order', text: 'A purchase immediately at the best current price.' },
              { term: 'Limit order', text: 'A purchase only if the price is within the set limit.' },
              { term: 'Rebalancing', text: 'Bringing the portfolio back to the target allocation.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agent strategy', text: 'Choose a model portfolio or let the AI suggest an allocation. The agent makes purchase proposals and rebalances with new money.' },
      { view: 'tools', label: 'DCA calculator', text: 'Calculate the result of your monthly amount and period.' },
      { view: 'portfolio', label: 'Portfolio', text: 'Follow how far your actual allocation is from the target.' },
    ],
  },
  {
    id: 'costs',
    title: 'Costs',
    icon: 'percent',
    lead: 'You cannot control returns, but you can control costs. Why small percentages turn into large sums over decades and how to keep costs low.',
    sections: [
      {
        title: 'Why do costs matter so much?',
        blocks: [
          { kind: 'text', text: 'Market returns are uncertain: +20% one year, −10% the next. Costs, however, are certain. They are paid every year, in good years and bad. Every euro that goes to fees no longer grows with compound interest.' },
          { kind: 'text', text: 'That is why reducing costs is one of the few things that reliably improves your expected result. Higher costs do not mean a better fund. Rather the opposite: research shows that low-cost funds have done better on average over the long run.' },
        ],
      },
      {
        title: 'Expense ratio (TER, ongoing charges)',
        blocks: [
          { kind: 'text', text: 'The expense ratio (total expense ratio, TER) is a fund’s annual management fee as a percentage of your investment. You do not see it as an invoice: the fund takes it daily from the fund’s assets and it is already included in the unit price. That is why it is easy to overlook.' },
          { kind: 'text', text: 'Broad index ETFs usually have an expense ratio of 0.05–0.3% a year. Actively managed funds and many bank funds often charge 1–2%. The difference seems small, but over a long time it is very large.' },
          {
            kind: 'example',
            title: '€10,000 for 30 years, market return 6% a year',
            rows: [['Without costs', '≈ €57,435'], ['Expense ratio 0.2%', '≈ €54,271'], ['Expense ratio 1%', '≈ €43,219'], ['Expense ratio 1.5%', '≈ €37,453']],
            note: 'The difference between a 0.2% and a 1.5% fund is about €16,800, more than the original investment. The calculation subtracts the expense ratio from the return every year.',
          },
          { kind: 'tip', text: 'The funds of the agent’s model portfolios (VWCE and VAGF) have an expense ratio below 0.25% a year. You can find the exact and current figure on the fund’s information sheet (KID or factsheet).' },
        ],
      },
      {
        title: 'Trading fees',
        blocks: [
          { kind: 'text', text: 'A broker charges a fee for every purchase and sale. It can be a fixed amount, a percentage of the trade or a combination with a minimum fee. A minimum fee makes small trades expensive in percentage terms.' },
          {
            kind: 'example',
            title: 'Same fee, different trade amount (example: €3 per trade)',
            rows: [['Purchase €50', '6% of the amount'], ['Purchase €200', '1.5% of the amount'], ['Purchase €500', '0.6% of the amount'], ['Purchase €1,000', '0.3% of the amount']],
            note: 'The fee is an example. Check your broker’s price list, because fees differ by exchange and currency.',
          },
          { kind: 'text', text: 'If the trading fee is relatively high, it may be more sensible to buy less often with a larger amount, for example every two or three months instead of a small amount every month. In the agent settings, “amount per proposal” also sets how large a purchase the agent proposes at a time.' },
        ],
      },
      {
        title: 'Currency exchange',
        blocks: [
          { kind: 'text', text: 'If your money is in euros but you buy a share traded in dollars, the money has to be exchanged first. The broker charges a fee for this or uses a rate worse than the market rate. When you sell, you exchange the money back and pay again.' },
          { kind: 'text', text: 'You can avoid this cost by buying a fund traded in euros, for example on Xetra. The shares inside the fund are in different currencies, but you buy and sell in euros and do not have to exchange currency yourself.' },
        ],
      },
      {
        title: 'Bid-ask spread',
        blocks: [
          { kind: 'text', text: 'At any moment an exchange has two prices: the highest price buyers are willing to pay (bid) and the lowest price sellers are willing to accept (ask). The difference is the spread. With a market order you pay the ask price and if you sold immediately you would get the bid price, so the difference is your cost.' },
          { kind: 'text', text: 'For large and popular ETFs the spread is very small during main trading hours. For funds with low trading volume and around the market open and close it can be noticeably larger. A limit order helps avoid a bad price.' },
          { kind: 'tip', text: 'Prefer buying in the middle of the trading day rather than right at the open. On Xetra, for example, 10:00–17:00 German time works well.' },
        ],
      },
      {
        title: 'Hidden and expensive products',
        blocks: [
          { kind: 'text', text: 'Besides the management fee, some investment products have an entry fee (a percentage of every contribution), an exit fee or a performance fee. Some investment and insurance products combine several layers of fees that together can reach 2–3% a year.' },
          { kind: 'text', text: 'Before buying, always ask: what is the total annual cost as a percentage, and is there an entry or exit fee? In the EU, every fund offered to retail investors must have a key information document (KID) where the costs are shown in a uniform format.' },
        ],
      },
      {
        title: 'How to keep costs low',
        blocks: [
          {
            kind: 'steps',
            title: 'Checklist',
            items: [
              'Prefer broad index ETFs with an expense ratio below 0.3%',
              'Choose a broker with low trading and custody fees',
              'Do not buy in amounts so small that the minimum fee is a large share',
              'Buy funds traded in euros when possible',
              'Use a limit order and do not trade right at the market open',
              'Do not trade often: every purchase and sale costs money',
            ],
          },
        ],
      },
      {
        title: 'Key terms',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Expense ratio (TER)', text: 'A fund’s annual management fee as a percentage of the investment value.' },
              { term: 'Trading fee', text: 'The broker’s fee for every purchase and sale.' },
              { term: 'Minimum fee', text: 'The smallest fee a broker charges regardless of the trade amount.' },
              { term: 'Currency exchange fee', text: 'The cost when money has to be exchanged into another currency for a purchase.' },
              { term: 'Spread', text: 'The difference between the buy and sell price on an exchange.' },
              { term: 'Entry fee', text: 'A one-off fee as a percentage of a contribution.' },
              { term: 'KID', text: 'The key information document showing a fund’s risks and costs in a uniform format.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'tools', label: 'DCA calculator', text: 'Compare how much the result changes when the expected return is lower by the costs.' },
      { view: 'agent', label: 'Agent limits and strategy', text: '“Amount per proposal” and the price deviation limit help keep trading fees and spreads under control.' },
    ],
  },
  {
    id: 'europe',
    title: 'European investor',
    icon: 'globe',
    lead: 'Why a European retail investor cannot buy US funds, what a UCITS ETF is, how to choose the right exchange and currency and how your money is protected.',
    sections: [
      {
        title: 'Why are US funds not available?',
        blocks: [
          { kind: 'text', text: 'Many investing books and forums recommend US funds such as VOO, VTI or VT. As a retail investor living in the European Union you usually cannot buy them. The reason is an EU rule (the PRIIPs regulation): a fund offered to retail investors must have a key information document, a KID, in a set format and language. US funds do not produce such a document because they do not market themselves in Europe.' },
          { kind: 'text', text: 'The broker must follow the rule and rejects such a purchase. That is exactly what happened to this app’s agent: its first paper order for the US fund VXUS was rejected with a message that a KID was missing and the client was not eligible for the product.' },
          { kind: 'text', text: 'The restriction applies to funds, not single stocks. EU retail investors can buy shares of US companies (for example Apple or Microsoft) as usual. You can get the same US market as a fund through a European UCITS ETF.' },
          { kind: 'tip', text: 'This is not a drawback: European funds cover the same indices (S&P 500, the whole world, bonds) and often have equally low costs.' },
        ],
      },
      {
        title: 'What is UCITS?',
        blocks: [
          { kind: 'text', text: 'UCITS (Undertakings for Collective Investment in Transferable Securities) is the EU framework and quality label for funds. A UCITS fund must follow strict rules: money must be diversified (only a limited share can go into one company), the fund’s assets are held by an independent depositary separately from the fund manager, and the fund is supervised and must disclose its costs and risks.' },
          { kind: 'text', text: 'Most ETFs sold in Europe are UCITS funds domiciled in Ireland or Luxembourg. It is usually stated in the fund’s name, for example “Vanguard FTSE All-World UCITS ETF”.' },
        ],
      },
      {
        title: 'Fund domicile and ISIN',
        blocks: [
          { kind: 'text', text: 'The first two letters of a fund’s ISIN show the country where the fund is registered. IE means Ireland, LU Luxembourg and US the United States. That way you can quickly check whether it is a European fund.' },
          {
            kind: 'example',
            title: 'ISIN code and domicile',
            rows: [['VWCE (world stocks)', 'IE00BK5BQT80 · Ireland'], ['VAGF (world bonds)', 'IE00BG47KH54 · Ireland'], ['VTI (US stocks)', 'US9229087690 · USA']],
            note: 'The first two are UCITS funds available to EU retail investors. The third is a US fund that cannot be bought.',
          },
        ],
      },
      {
        title: 'Exchange, ticker and currency',
        blocks: [
          { kind: 'text', text: 'The same fund is often listed on several exchanges and in different currencies. Each exchange may have its own ticker, but the ISIN is the same everywhere. The units are the same: the only difference is where and in which currency you trade them.' },
          {
            kind: 'example',
            title: 'Vanguard FTSE All-World (accumulating), ISIN IE00BK5BQT80',
            rows: [['Xetra (Germany)', 'VWCE · EUR'], ['London', 'VWRA · USD'], ['Amsterdam, Milan and others', 'in euros']],
          },
          { kind: 'text', text: 'For a euro investor it is usually sensible to choose a euro listing on a large exchange. That way you do not have to exchange currency with every purchase, and thanks to high trading volume the spread is small. Xetra is one of Europe’s largest ETF trading venues, which is why the agent uses Xetra listings too.' },
          { kind: 'text', text: 'Note: the trading currency and the fund currency are different things. VWCE trades in euros, but its base currency is the dollar and the fund holds shares in many currencies. Buying in euros saves the exchange fee, but it does not remove currency risk (see the chapter “Risk and return”).' },
        ],
      },
      {
        title: 'How to find the right fund',
        blocks: [
          { kind: 'text', text: 'You can compare funds on fund search websites (for example justETF) and on the fund manager’s website. The most important information is in the fund’s factsheet and key information document (KID).' },
          {
            kind: 'steps',
            title: 'What to check',
            items: [
              'Whether the name includes UCITS and the ISIN starts with IE or LU',
              'Which index the fund tracks and how broad it is',
              'Expense ratio (TER): below 0.3% for a broad index fund',
              'Fund size: a fund of several hundred million or a billion euros is more stable',
              'Accumulating (Acc) or distributing (Dist)',
              'Whether the broker offers it in euros on a large exchange, for example Xetra',
            ],
          },
          { kind: 'text', text: 'The factsheet also shows the replication method. Physical replication means the fund actually buys the shares in the index. Synthetic replication means the fund achieves the index return through contracts. For a beginner, physical replication is easier to understand.' },
        ],
      },
      {
        title: 'How your money is protected',
        blocks: [
          { kind: 'text', text: 'A fund’s assets do not belong to the fund manager. The shares of a UCITS fund are held separately by a depositary, and if the fund manager went bankrupt, the fund’s assets would still belong to the unit holders.' },
          { kind: 'text', text: 'A broker must also keep clients’ securities and cash separate from its own assets. If the broker went bankrupt, the units you bought are not the broker’s property. In addition, the EU has investor compensation schemes that cover the loss if a broker cannot return your assets due to bankruptcy or misconduct. The EU minimum is €20,000 per investor. Some countries compensate 90% of the claim, and the exact terms depend on the country and the broker.' },
          { kind: 'tip', text: 'Investor protection does not protect against market falls. It protects you when an intermediary cannot return your assets. The risk of value fluctuations always stays with the investor.' },
        ],
      },
      {
        title: 'Key terms',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'UCITS', text: 'The EU fund framework with strict diversification, supervision and disclosure rules.' },
              { term: 'KID', text: 'The key information document every fund offered to EU retail investors must have.' },
              { term: 'PRIIPs', text: 'The EU regulation that requires a KID.' },
              { term: 'Domicile', text: 'The country where the fund is registered (the first two letters of the ISIN).' },
              { term: 'Listing', text: 'Trading of a fund on a specific exchange in a specific currency.' },
              { term: 'Trading currency', text: 'The currency in which you buy and sell on the exchange.' },
              { term: 'Fund currency', text: 'The currency in which the fund calculates its value. Can differ from the trading currency.' },
              { term: 'Xetra', text: 'The electronic trading system of the Frankfurt Stock Exchange, one of Europe’s largest ETF trading venues.' },
              { term: 'Depositary', text: 'An independent institution that holds the fund’s assets separately from the fund manager.' },
              { term: 'Replication', text: 'How a fund tracks its index: physically by buying the shares or synthetically with contracts.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agent model portfolios', text: 'Ready-made allocations with UCITS funds traded in euros on Xetra (VWCE, VAGF).' },
      { view: 'stocks', label: 'Watchlist', text: 'Add a Xetra fund to the watchlist as VWCE.DE and see its price in euros.' },
    ],
  },
  {
    id: 'mistakes',
    title: 'Common mistakes',
    icon: 'alert',
    lead: 'The mistakes that cost investors the most. They are usually not bad funds but bad decisions: timing, emotions, costs and too much risk.',
    sections: [
      {
        title: 'Timing the market',
        blocks: [
          { kind: 'text', text: 'The temptation is strong: sell before a fall and buy back before a rise. But that requires predicting correctly twice: when to get out and when to get back in. Even professionals do not do it consistently.' },
          { kind: 'text', text: 'The market’s best days often come right after the worst ones, in the middle of the greatest uncertainty. Those who are out of the market during a fall often miss the recovery too. Missing just a few of the best days can noticeably reduce the long-term result.' },
          { kind: 'tip', text: 'Time in the market matters more than timing the market. Investing a fixed amount regularly solves the timing question automatically.' },
        ],
      },
      {
        title: 'Panic selling and emotions',
        blocks: [
          { kind: 'text', text: 'People feel a loss about twice as strongly as a gain of the same size. That is why a 20% fall feels unbearable, even though for a long-term investor it is a normal event. Selling during a fall turns a temporary fall into a permanent loss.' },
          {
            kind: 'example',
            title: 'The 2020 COVID crisis (S&P 500)',
            rows: [['February–March', 'fall of about −34%'], ['Those who sold in March', 'the loss stayed'], ['Those who kept going', 'the previous peak was back by August']],
            note: 'Every fall is different and the recovery time is not known in advance. But falls are normal on the stock market and should be expected before you start investing.',
          },
          { kind: 'text', text: 'The opposite emotion is just as dangerous: FOMO (fear of missing out). When everyone is talking about a share or a cryptocurrency that has doubled in months, it feels like you have to buy right now. Often people then buy at the top.' },
          { kind: 'tip', text: 'Write down your plan before the market falls: what allocation, how much a month and what you will do during a fall (answer: nothing, you keep following the plan).' },
        ],
      },
      {
        title: 'Too little diversification',
        blocks: [
          { kind: 'text', text: 'A few single stocks you know well, or only companies from your own country, feel safe because they are familiar. But familiar does not mean lower risk. Problems in one company or a small market can take a large part of the portfolio.' },
          { kind: 'text', text: 'Investing a lot in the company you work for is especially risky. If the company does badly, you may lose both your job and your savings at once.' },
          { kind: 'tip', text: 'If you want to experiment with single stocks, keep them a small part (for example up to 10%) and the main part in a broad index fund.' },
        ],
      },
      {
        title: 'Chasing hot themes',
        blocks: [
          { kind: 'text', text: 'Social media and the news always have some “next big thing”: a new technology, sector or share that has recently risen a lot. By the time a theme reaches the general public, much of the rise is often already priced in. Past returns do not predict future ones.' },
          { kind: 'text', text: 'Thematic funds (for example artificial intelligence, clean energy or cannabis ETFs) are narrower, more expensive and more volatile than the broad market. Many of them were launched exactly when the theme was most popular.' },
        ],
      },
      {
        title: 'High costs and too much trading',
        blocks: [
          { kind: 'text', text: 'Every purchase and sale costs a trading fee and the spread, and every percent of annual expense ratio noticeably reduces the result over decades (see the chapter “Costs”). Frequent trading does not mean a better result; research suggests rather the opposite.' },
          { kind: 'text', text: 'Looking at the portfolio too often also encourages unnecessary decisions. Daily fluctuations are noise. For a long-term investor it is enough to look at the portfolio once a month or once a quarter and rebalance once a year.' },
        ],
      },
      {
        title: 'Leverage and complex products',
        blocks: [
          { kind: 'text', text: 'Leverage means investing with borrowed money or with products that amplify market moves (for example 2x or 3x ETFs, CFDs, options). Profits grow, but so do losses, and you can lose more than you originally invested.' },
          {
            kind: 'example',
            title: 'A daily leveraged ETF in a volatile market',
            rows: [['Market: day 1 +10%, day 2 −10%', '€100 → €110 → €99'], ['2x leveraged fund: +20%, −20%', '€100 → €120 → €96']],
            note: 'The market fell 1% in two days, the leveraged fund 4%. In a volatile market, a daily leveraged product loses value over time even if the market returns to its starting level.',
          },
          { kind: 'text', text: 'Rule for beginners: if you cannot explain in your own words how a product makes money and when it loses money, do not buy it. The agent is set up so that it never uses leverage or short selling.' },
        ],
      },
      {
        title: 'Scams',
        blocks: [
          { kind: 'text', text: 'Investment scams often look professional. Typical signs: a certain and high return is promised, time pressure is created (“the offer is valid only today”), a stranger “adviser” calls or writes on social media, you are asked to install remote access software or to transfer money to a crypto wallet or an unknown account.' },
          {
            kind: 'steps',
            title: 'Check before transferring money',
            items: [
              'Whether the company is licensed by a financial regulator (in Estonia the Financial Supervision Authority)',
              'Whether the company is on the regulator’s warning list',
              'Whether the return is promised as certain: that is always a warning sign',
              'Whether you are being rushed: a real investment can wait until tomorrow',
              'Never give anyone your passwords, codes or access to your computer',
            ],
          },
        ],
      },
      {
        title: 'Investing without a buffer and a plan',
        blocks: [
          { kind: 'text', text: 'If you invest money you may need soon, you may be forced to sell at a bad moment. A buffer for unexpected costs and a clear goal with a time frame (see the chapter “Getting started”) protect you from this.' },
          { kind: 'text', text: 'Sticking to the plan matters just as much. Changing the strategy with every piece of news or mood means no strategy can ever work. Change the plan when your life changes (goal, income, horizon), not when the market changes.' },
        ],
      },
      {
        title: 'Summary: rules that help',
        blocks: [
          {
            kind: 'steps',
            title: 'Checklist',
            items: [
              'A buffer before investing, expensive debts paid off',
              'Invest money you will not need for at least 5 years',
              'Broad and cheap index funds make up the main part',
              'Invest regularly and automatically',
              'Diversify across companies, countries and asset classes',
              'Choose an allocation you can hold even during a fall',
              'Keep costs low and trade rarely',
              'Do not use leverage or products you do not understand',
              'Do not time the market or sell in panic',
              'Check who you are dealing with before transferring money',
            ],
          },
        ],
      },
      {
        title: 'Key terms',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Market timing', text: 'Trying to buy before a rise and sell before a fall.' },
              { term: 'Panic selling', text: 'Selling out of fear during a fall, which turns a temporary fall into a permanent loss.' },
              { term: 'FOMO', text: 'Fear of missing out, which makes people buy after a big rise.' },
              { term: 'Loss aversion', text: 'A loss is felt more strongly than a gain of the same size.' },
              { term: 'Thematic fund', text: 'A fund focused on a narrow theme or sector.' },
              { term: 'Leverage', text: 'Borrowed money or a product that amplifies both profit and loss.' },
              { term: 'CFD', text: 'A contract for difference used to speculate on price moves, usually with leverage.' },
              { term: 'Licence', text: 'Permission from a financial regulator to provide financial services.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agent limits and kill switch', text: 'Code enforces limits that emotion cannot change: amount, trades per day, buy only, no leverage.' },
      { view: 'tools', label: 'DCA calculator', text: 'See what sticking to a plan gives you over a long time.' },
      { view: 'portfolio', label: 'Portfolio', text: 'Check it once a month or quarter, not every day.' },
    ],
  },
]
