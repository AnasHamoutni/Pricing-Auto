import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function Modeling() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold tracking-tight">Modélisation GLM</h2>
        <p className="text-muted-foreground mt-2">
          Entraînez vos modèles de fréquence et sévérité
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Configuration du modèle</CardTitle>
          <CardDescription>
            Définissez les paramètres de votre modèle GLM
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            Interface de modélisation à implémenter
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
