import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const steps = [
    {
      title: '1. Ingestion de données',
      description: 'Importez vos fichiers de primes et sinistres (CSV, Parquet, SAS)',
      href: '/ingest',
      icon: '📥',
    },
    {
      title: '2. Mapping des champs',
      description: 'Associez vos colonnes source au schéma cible',
      href: '/mapping',
      icon: '🗺️',
    },
    {
      title: '3. Jointure des données',
      description: 'Créez le dataset d\'expérience en joignant primes et sinistres',
      href: '/join',
      icon: '🔗',
    },
    {
      title: '4. Modélisation GLM',
      description: 'Entraînez des modèles de fréquence et sévérité',
      href: '/modeling',
      icon: '📊',
    },
    {
      title: '5. Tables tarifaires',
      description: 'Générez vos grilles de tarification',
      href: '/pricing',
      icon: '💰',
    },
    {
      title: '6. Backtesting',
      description: 'Analysez l\'impact de votre nouvelle tarification',
      href: '/backtest',
      icon: '📈',
    },
  ]

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Tableau de bord</h2>
        <p className="text-muted-foreground mt-2">
          Bienvenue dans Actuelia Afrique – Auto Pricing Suite
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {steps.map((step) => (
          <Card key={step.title} className="hover:shadow-md transition-shadow">
            <CardHeader>
              <div className="text-4xl mb-2">{step.icon}</div>
              <CardTitle className="text-lg">{step.title}</CardTitle>
              <CardDescription>{step.description}</CardDescription>
            </CardHeader>
            <CardContent>
              <Link to={step.href}>
                <Button variant="outline" className="w-full">
                  Accéder
                </Button>
              </Link>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Démarrage rapide</CardTitle>
          <CardDescription>
            Guide pour commencer avec votre premier projet de tarification
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <ol className="list-decimal list-inside space-y-2 text-sm">
            <li>Téléversez vos fichiers de primes et sinistres dans la section Ingestion</li>
            <li>Configurez le mapping de vos colonnes vers le schéma requis</li>
            <li>Joignez les datasets pour créer votre base d'expérience</li>
            <li>Lancez l'entraînement de vos modèles GLM (fréquence × sévérité)</li>
            <li>Générez votre table tarifaire avec les chargements appropriés</li>
            <li>Effectuez un backtesting pour valider l'impact</li>
            <li>Utilisez l'outil de devis pour calculer des primes individuelles</li>
          </ol>
        </CardContent>
      </Card>
    </div>
  )
}
