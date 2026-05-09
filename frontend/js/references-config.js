(function () {
    var MODULES = [
        { key: 'wilayas', endpoint: '/wilayas/', fr: 'Wilayas', ar: 'الولايات' },
        { key: 'communes', endpoint: '/communes/', fr: 'Communes', ar: 'البلديات' },
        { key: 'niveau_instructions', endpoint: '/niveau_instructions/', fr: 'Niveaux d\'instruction', ar: 'مستويات التعليم' },
        { key: 'formation_agricoles', endpoint: '/formation_agricoles/', fr: 'Formations agricoles', ar: 'التكوينات الفلاحية' },
        { key: 'statut_juridiques', endpoint: '/statut_juridiques/', fr: 'Statuts juridiques', ar: 'الأوضاع القانونية' },
        { key: 'type_accessibilites', endpoint: '/type_accessibilites/', fr: 'Types d\'accessibilite', ar: 'أنواع إمكانية الوصول' },
        { key: 'mode_exploitations', endpoint: '/mode_exploitations/', fr: 'Modes d\'exploitation', ar: 'أنماط الاستغلال' },
        { key: 'statut_terres', endpoint: '/statut_terres/', fr: 'Statuts des terres', ar: 'أوضاع الأراضي' },
        { key: 'type_superficies', endpoint: '/type_superficies/', fr: 'Types de superficie', ar: 'أنواع المساحات' },
        { key: 'source_energie_types', endpoint: '/source_energie_types/', fr: 'Types de sources d\'energie', ar: 'أنواع مصادر الطاقة' },
        { key: 'categorie_cultures', endpoint: '/categorie_cultures/', fr: 'Categories de culture', ar: 'فئات المحاصيل' },
        { key: 'type_cultures', endpoint: '/type_cultures/', fr: 'Types de culture', ar: 'أنواع المحاصيل' },
        { key: 'type_arbres', endpoint: '/type_arbres/', fr: 'Types d\'arbres', ar: 'أنواع الأشجار' },
        { key: 'type_animals', endpoint: '/type_animals/', fr: 'Types d\'animaux', ar: 'أنواع الحيوانات' },
        { key: 'categorie_bovins', endpoint: '/categorie_bovins/', fr: 'Categories de bovins', ar: 'فئات الأبقار' },
        { key: 'type_avicultures', endpoint: '/type_avicultures/', fr: 'Types d\'aviculture', ar: 'أنواع الدواجن' },
        { key: 'type_ruches', endpoint: '/type_ruches/', fr: 'Types de ruches', ar: 'أنواع خلايا النحل' },
        { key: 'categorie_batiments', endpoint: '/categorie_batiments/', fr: 'Categories de batiments', ar: 'فئات المباني' },
        { key: 'type_batiments', endpoint: '/type_batiments/', fr: 'Types de batiments', ar: 'أنواع المباني' },
        { key: 'type_materiels', endpoint: '/type_materiels/', fr: 'Types de materiels', ar: 'أنواع المعدات' },
        { key: 'type_ouvrage_eaus', endpoint: '/type_ouvrage_eaus/', fr: 'Types d\'ouvrages d\'eau', ar: 'أنواع المنشآت المائية' },
        { key: 'mode_irrigations', endpoint: '/mode_irrigations/', fr: 'Modes d\'irrigation', ar: 'أنماط الري' },
        { key: 'mode_stockage_eaus', endpoint: '/mode_stockage_eaus/', fr: 'Modes de stockage des eaux', ar: 'أنماط تخزين المياه' },
        { key: 'type_travails', endpoint: '/type_travails/', fr: 'Types de travail', ar: 'أنواع العمل' },
        { key: 'type_temps_travails', endpoint: '/type_temps_travails/', fr: 'Types de temps de travail', ar: 'أنواع أوقات العمل' },
        { key: 'sexes', endpoint: '/sexes/', fr: 'Sexes', ar: 'الجنس' },
        { key: 'type_assurances', endpoint: '/type_assurances/', fr: 'Types d\'assurance', ar: 'أنواع التأمين' },
        { key: 'nature_exploitants', endpoint: '/nature_exploitants/', fr: 'Nature des exploitants', ar: 'طبيعة المستغلين' },
        { key: 'type_activites', endpoint: '/type_activites/', fr: 'Types d\'activite', ar: 'أنواع الأنشطة' },
        { key: 'type_telephones', endpoint: '/type_telephones/', fr: 'Types de telephone', ar: 'أنواع الهواتف' },
        { key: 'recensement_statuss', endpoint: '/recensement_statuss/', fr: 'Statuts de recensement', ar: 'حالات التعداد' },
        { key: 'type_financements', endpoint: '/type_financements/', fr: 'Types de financement', ar: 'أنواع التمويل' },
        { key: 'type_credit_bancaires', endpoint: '/type_credit_bancaires/', fr: 'Types de credit bancaire', ar: 'أنواع القروض البنكية' },
        { key: 'type_soutien_publics', endpoint: '/type_soutien_publics/', fr: 'Types de soutien public', ar: 'أنواع الدعم العمومي' },
        { key: 'type_assurances_agricoles', endpoint: '/type_assurances_agricoles/', fr: 'Types d\'assurance agricole', ar: 'أنواع التأمينات الفلاحية' },
        { key: 'type_etablissements_proximite', endpoint: '/type_etablissements_proximite/', fr: 'Types d\'etablissements de proximite', ar: 'أنواع مؤسسات القرب' },
        { key: 'type_ecoulements', endpoint: '/type_ecoulements/', fr: 'Types d\'ecoulement', ar: 'أنواع التصريف' },
        { key: 'type_marches', endpoint: '/type_marches/', fr: 'Types de marches', ar: 'أنواع الأسواق' },
        { key: 'type_organisations_agricoles', endpoint: '/type_organisations_agricoles/', fr: 'Types d\'organisations agricoles', ar: 'أنواع التنظيمات الفلاحية' }
    ];

    function pickIcon(endpoint) {
        if (endpoint.indexOf('wilaya') >= 0 || endpoint.indexOf('commune') >= 0) return 'fas fa-map-marked-alt';
        if (endpoint.indexOf('culture') >= 0 || endpoint.indexOf('arbre') >= 0) return 'fas fa-seedling';
        if (endpoint.indexOf('animal') >= 0 || endpoint.indexOf('bovin') >= 0 || endpoint.indexOf('aviculture') >= 0 || endpoint.indexOf('ruche') >= 0) return 'fas fa-paw';
        if (endpoint.indexOf('batiment') >= 0) return 'fas fa-warehouse';
        if (endpoint.indexOf('eau') >= 0 || endpoint.indexOf('irrigation') >= 0) return 'fas fa-tint';
        if (endpoint.indexOf('assurance') >= 0 || endpoint.indexOf('financement') >= 0 || endpoint.indexOf('credit') >= 0 || endpoint.indexOf('soutien') >= 0) return 'fas fa-coins';
        if (endpoint.indexOf('statut') >= 0 || endpoint.indexOf('status') >= 0) return 'fas fa-flag';
        if (endpoint.indexOf('telephone') >= 0) return 'fas fa-phone';
        if (endpoint.indexOf('sexe') >= 0) return 'fas fa-venus-mars';
        if (endpoint.indexOf('travail') >= 0) return 'fas fa-briefcase';
        return 'fas fa-list-ul';
    }

    window.ReferenceModules = MODULES.map(function (moduleDef) {
        return {
            key: moduleDef.key,
            endpoint: moduleDef.endpoint,
            fr: moduleDef.fr,
            ar: moduleDef.ar,
            icon: pickIcon(moduleDef.endpoint)
        };
    });
})();
