"""Step 7: speaker predictions from the conversation context, for turns with no identified voice."""
PREDICTED={2:"Tom",5:"Jared",7:"Jared",11:"Jack",13:"Jack",18:"Jack",24:"Jack",25:"Jared",29:"Dario",31:"Jack",
34:"Jack",36:"Jack",37:"Jack",39:"Dario",40:"Daniela",42:"Dario",52:"Dario",56:"Jack",58:"Jack",
62:"Daniela",63:"Jack",64:"Jack",65:"Jack",66:"Dario",67:"Daniela",70:"Daniela",71:"Sam",72:"Daniela",73:"Dario",
76:"Dario",77:"Daniela",78:"Jared",80:"Dario",82:"Daniela",83:"Dario",85:"Jack",87:"Jack",89:"Jack",95:"Daniela",
97:"Jared",100:"Tom",102:"Tom",105:"Jack",107:"Jack",109:"Jack",111:"Daniela",112:"Tom",114:"Daniela",118:"Daniela",
121:"Tom",126:"Tom",131:"Daniela",132:"Jack",133:"Dario",137:"Jack",139:"Daniela",141:"Dario",143:"Jack",145:"Jack",
147:"Jack",148:"Tom",149:"Jack",153:"Jack",155:"Jack",156:"Daniela",158:"Dario",160:"Sam",162:"Sam",165:"Jack",
167:"Dario",169:"Daniela",170:"Jack",171:"Sam",174:"Dario",181:"Jack",183:"Jack",184:"Dario",185:"Daniela",187:"Jack",
188:"Daniela",190:"Jack",194:"Jared",196:"Dario",197:"Sam",199:"Sam",200:"Jared",204:"Dario",206:"Jack",208:"Jack",
211:"Tom",214:"Jack",221:"Jack",223:"Jack",225:"Jack",227:"Jack",232:"Daniela",237:"Tom",239:"Tom",242:"Dario",
244:"Daniela",246:"Daniela",248:"Daniela",249:"Jack",251:"Daniela",253:"Dario",254:"Daniela",257:"Daniela",260:"Jared",
262:"Dario",263:"Daniela",265:"Daniela",267:"Daniela",269:"Daniela",271:"Daniela",273:"Daniela",276:"Dario",278:"Jack",
280:"Jack",283:"Daniela",284:"Dario",285:"Jack",287:"Daniela",289:"Dario",291:"Daniela",292:"Dario",293:"Jack",
295:"Daniela",297:"Daniela",299:"Daniela",301:"Daniela",303:"Daniela",306:"Dario",308:"Dario",312:"Dario",314:"Jack",
316:"Jack",320:"Dario",324:"Jack",325:"Dario",327:"Jack",333:"Daniela",334:"Chris",339:"Jack",341:"Daniela",342:"Dario",
344:"Jack",345:"Daniela",347:"Daniela",350:"Dario",352:"Jack",353:"Daniela",354:"Dario",355:"Sam",356:"Tom"}

# clear voice that differs from both neighbours (not leakage from the next speaker): audio evidence, overrides context
CLEAR_VOICE={2:"Tom",18:"Jack",31:"Dario",42:"Dario",62:"Daniela",70:"Daniela",72:"Daniela",77:"Jack",111:"Daniela",
            114:"Daniela",145:"Daniela",149:"Daniela",171:"Daniela",204:"Jack",306:"Daniela"}
PREDICTED.update(CLEAR_VOICE)
