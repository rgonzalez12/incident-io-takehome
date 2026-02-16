{
  sync_id: 'rgonzalez12/incident-io-takehome',
  pipelines: [
    // =========================================================================
    // Pipeline 1: Teams
    // Comes first since products and people reference teams
    // We preserve the existing members and escalation_paths attributes
    // using schema_only so the importer doesn't try to remove them
    // =========================================================================
    {
      sources: [
        {
          'local': {
            files: ['data/teams.json'],
          },
        },
      ],
      outputs: [
        {
          name: 'Team',
          description: 'A team within the organisation.',
          type_name: 'Custom["Team"]',
          source: {
            name: '$.name',
            external_id: '$.id',
          },
          attributes: [
            {
              id: 'members',
              name: 'Members',
              type: 'User',
              array: true,
              schema_only: true,
            },
            {
              id: 'escalation_paths',
              name: 'Escalation paths',
              type: 'EscalationPath',
              array: true,
              schema_only: true,
            },
          ],
        },
      ],
    },

    // =========================================================================
    // Pipeline 2: Products
    // References teams, so it has to come after pipeline 1
    // =========================================================================
    {
      sources: [
        {
          'local': {
            files: ['data/products.json'],
          },
        },
      ],
      outputs: [
        {
          name: 'Product',
          description: 'A product or service within the org.',
          type_name: 'Custom["Product"]',
          source: {
            name: '$.name',
            external_id: '$.id',
          },
          attributes: [
            {
              id: 'teams',
              name: 'Teams',
              type: 'Custom["Team"]',
              array: true,
              source: '$.teams',
            },
          ],
        },
      ],
    },

    // =========================================================================
    // Pipeline 3: People
    // References both teams and products, so it comes last
    // =========================================================================
    {
      sources: [
        {
          'local': {
            files: ['data/people.json'],
          },
        },
      ],
      outputs: [
        {
          name: 'Person',
          description: 'A person within the org.',
          type_name: 'Custom["Person"]',
          source: {
            name: '$.name',
            external_id: '$.id',
          },
          attributes: [
            {
              id: 'email',
              name: 'Email',
              type: 'String',
              source: '$.email',
            },
            {
              id: 'team',
              name: 'Team',
              type: 'Custom["Team"]',
              source: '$.team',
            },
            {
              id: 'product',
              name: 'Product',
              type: 'Custom["Product"]',
              source: '$.product',
            },
          ],
        },
      ],
    },
  ],
}